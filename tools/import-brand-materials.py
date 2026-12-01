"""Import user-provided Draw.io HTML and photographs without modifying originals.

Requires Pillow. Usage: python tools/import-brand-materials.py SOURCE_DIRECTORY
Optional --pillow-path points at an existing local Pillow installation.
"""
import argparse
import base64
from collections import defaultdict
import hashlib
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile


class GraphHTML(HTMLParser):
    def __init__(self):
        super().__init__()
        self.graph = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if "data-mxgraph" in attributes:
            self.graph = json.loads(attributes["data-mxgraph"])


class PlainText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag in ("br", "p", "div", "li"):
            self.parts.append("\n")
        if tag == "a" and dict(attrs).get("href"):
            self.links.append(dict(attrs)["href"])

    def handle_endtag(self, tag):
        if tag in ("p", "div", "li"):
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data)


def plain(value):
    parser = PlainText()
    parser.feed(value)
    lines = [re.sub(r"\s+", " ", html.unescape(line)).strip()
             for line in "".join(parser.parts).splitlines()]
    return "\n".join(line for line in lines if line), parser.links


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def record_archives(source, manifest):
    """Prove that an omitted large ZIP contains already imported photographs."""
    known = {photo["sourceSha256"]: photo["path"] for photo in manifest["photographs"]}
    manifest["archives"] = []
    for path in sorted(source.glob("*.zip")):
        entries = []
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                if entry.is_dir() or entry.filename.startswith("__MACOSX/") or Path(entry.filename).name.startswith("._"):
                    continue
                if Path(entry.filename).suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
                    continue
                digest = hashlib.sha256()
                with archive.open(entry) as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        digest.update(chunk)
                value = digest.hexdigest()
                if value not in known:
                    raise ValueError(f"Archive-only photograph must be imported first: {path.name}/{entry.filename}")
                entries.append({"path": entry.filename, "sourceSha256": value, "webpPath": known[value]})
        manifest["archives"].append({"source": path.name, "sha256": sha(path), "bytes": path.stat().st_size,
                                     "status": "all-photographs-already-imported", "entries": entries})


def webp(source, target):
    from PIL import Image, ImageOps
    target.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image = ImageOps.exif_transpose(image)
        original_size = image.size
        image.thumbnail((1920, 1920), Image.Resampling.LANCZOS)
        image = image.convert("RGBA" if image.mode == "RGBA" else "RGB")
        image.save(target, "WEBP", quality=84, method=6)
        return {"originalDimensions": list(original_size), "dimensions": list(image.size),
                "bytes": target.stat().st_size, "sha256": sha(target)}


def extract_diagram(source, slug, package):
    import io
    parser = GraphHTML()
    parser.feed(source.read_text(encoding="utf-8"))
    if not parser.graph:
        raise ValueError(f"No mxGraph in {source.name}")
    document = ET.fromstring(parser.graph["xml"])
    pages = []
    embedded = {}
    for cell in document.iter("mxCell"):
        style = cell.get("style", "")
        match = re.search(r"(?:^|;)image=(data:image/[^;]+|data:image/[^;]+;base64,[^;]+)", style)
        # Draw.io uses data:image/png,BASE64 inside a semicolon-delimited style.
        if match and "," in match.group(1):
            data_url = match.group(1)
            if ";base64," in style[match.start():]:
                full = re.search(r"image=(data:image/[^;]+;base64,[^;]+)", style)
                if full:
                    match, data_url = full, full.group(1)
            raw = base64.b64decode(data_url.split(",", 1)[1])
            key = hashlib.sha256(raw).hexdigest()
            target = package / "embedded" / f"{key[:20]}.webp"
            if key not in embedded:
                info = webp(io.BytesIO(raw), target)
                embedded[key] = {"path": target.relative_to(package).as_posix(), **info}
            encoded = base64.b64encode(target.read_bytes()).decode("ascii")
            cell.set("style", style[:match.start(1)] + "data:image/webp," + encoded + style[match.end(1):])
    for page in document.findall("diagram"):
        if page.find("mxGraphModel") is None:
            raise ValueError("Compressed diagrams require decompression before import")
        cells = []
        for cell in page.findall(".//mxCell"):
            text, links = plain(cell.get("value", ""))
            geometry = cell.find("mxGeometry")
            style = cell.get("style", "")
            # Data URI pixels stay in the portable Draw.io, not the searchable JSON.
            style = re.sub(r"image=data:image/[^;]+", "image=[embedded-webp]", style)
            cells.append({**cell.attrib, "value": cell.get("value", ""), "style": style,
                          "text": text, "links": links,
                          "geometry": dict(geometry.attrib) if geometry is not None else {}})
        pages.append({"id": page.get("id"), "name": page.get("name"), "cells": cells})
    tree_path = package / "diagrams" / f"{slug}.drawio"
    tree_path.parent.mkdir(parents=True, exist_ok=True)
    ET.ElementTree(document).write(tree_path, encoding="utf-8", xml_declaration=True)
    write_json(package / "diagrams" / f"{slug}.json", {"source": source.name, "pages": pages})
    lines = [f"# {source.name}", "", "Извлеченные авторские материалы; не утвержденная клиентская редакция.", ""]
    for page in pages:
        lines += [f"## {page['name']}", ""]
        for cell in page["cells"]:
            if cell["text"]:
                lines += [f"### {cell['id']}", "", cell["text"], ""]
    (package / "diagrams" / f"{slug}.md").write_text("\n".join(lines), encoding="utf-8")
    return {"source": source.name, "sha256": sha(source), "originalBytes": source.stat().st_size,
            "drawio": tree_path.relative_to(package).as_posix(),
            "pages": [{"id": p["id"], "name": p["name"], "cells": len(p["cells"])} for p in pages],
            "embedded": list(embedded.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("--pillow-path", type=Path)
    args = parser.parse_args()
    if args.pillow_path:
        sys.path.insert(0, str(args.pillow_path.resolve()))
    root = Path(__file__).resolve().parents[1]
    package = root / "content" / "brand-2026-12-01"
    media = root / "outputs" / "eco-bunino-hugo" / "static" / "media" / "brand"
    package.mkdir(parents=True, exist_ok=True)
    manifest = {"schemaVersion": 1, "importDate": "2026-12-01", "sourceDirectoryName": args.source.name,
                "priority": ["zhanna", "brand"], "diagrams": [], "documents": [], "photographs": []}
    for prefix, slug in (("От жанны", "zhanna"), ("Контент для ПМ", "brand")):
        source = next(p for p in args.source.glob("*.html") if p.name.startswith(prefix))
        print(f"Extracting {source.name}", flush=True)
        manifest["diagrams"].append(extract_diagram(source, slug, package))
    for extension, name in (("*.md", "knowledge-base.md"), ("*.pdf", "project-2026-11-16.pdf")):
        source = next(args.source.glob(extension))
        target = package / "sources" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        manifest["documents"].append({"source": source.name, "path": target.relative_to(package).as_posix(),
                                      "sha256": sha(source), "bytes": source.stat().st_size})
    groups = defaultdict(list)
    sources = sorted(p for p in args.source.rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp") and p.is_file())
    for source in sources:
        groups[sha(source)].append(source)
    print(f"Photographs: {len(sources)} inputs, {len(groups)} unique", flush=True)
    for index, (digest, originals) in enumerate(groups.items(), 1):
        target = media / f"photo-{digest[:20]}.webp"
        info = webp(originals[0], target)
        manifest["photographs"].append({"sourceSha256": digest, "path": "media/brand/" + target.name,
            "originalBytes": originals[0].stat().st_size, **info,
            "sources": [{"path": p.relative_to(args.source).as_posix(), "description": p.stem,
                         "section": p.relative_to(args.source).parts[0]} for p in originals]})
        if index % 10 == 0 or index == len(groups):
            print(f"Converted {index}/{len(groups)}", flush=True)
    manifest["summary"] = {"inputPhotographs": len(sources), "uniquePhotographs": len(groups),
        "inputBytes": sum(p.stat().st_size for p in sources),
        "uniqueInputBytes": sum(p[0].stat().st_size for p in groups.values()),
        "webpBytes": sum(p["bytes"] for p in manifest["photographs"])}
    record_archives(args.source, manifest)
    write_json(package / "manifest.json", manifest)
    print(json.dumps(manifest["summary"], ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
