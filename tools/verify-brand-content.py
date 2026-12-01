"""Verify content integrity without claiming JavaScript/browser/model execution."""
import argparse
import base64
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "content" / "brand-2026-12-01"
STATIC = ROOT / "outputs" / "eco-bunino-hugo" / "static"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def initializer(path):
    text = path.read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(text.split("=", 1)[1].lstrip())[0]


class HTMLReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []

    def handle_starttag(self, tag, attributes):
        a = dict(attributes)
        for key in ("src", "href"):
            if a.get(key) and not re.match(r"(?:https?:|data:|#)", a[key]):
                self.references.append(a[key].split("?", 1)[0].split("#", 1)[0])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pillow-path", type=Path)
    parser.add_argument("--source", type=Path)
    parser.add_argument("--sync-runtime", action="store_true", help="Copy canonical files while preserving shared editor data")
    args = parser.parse_args()
    if args.pillow_path:
        sys.path.insert(0, str(args.pillow_path.resolve()))
    from PIL import Image
    checks = []

    def check(name, passed, details=None):
        record = {"name": name, "passed": bool(passed)}
        if details is not None:
            record["details"] = details
        checks.append(record)
        if not passed:
            print("FAIL:", name, details)

    source = load(PACKAGE / "copy.json")
    public = load(PACKAGE / "public.json")
    private = load(PACKAGE / "manager.json")
    manifest = load(PACKAGE / "manifest.json")
    original = initializer(STATIC / "story-public.js")
    original_manager = initializer(STATIC / "story-manager.js")
    check("All original scenes have complete brand frames and manager guidance",
          set(original["scenes"]).issubset(public["scenes"]) and set(public["scenes"]) == set(private["scenes"]))
    check("Every frame has text and captions", all(isinstance(s["title"], str) and s["title"].strip()
          and isinstance(s["context"], str) and s["context"].strip() and isinstance(s["captions"], list)
          for s in public["scenes"].values()))
    check("New content frames exist", all(s in public["main"] and s in public["scenes"] for s in ("B06", "B07", "B09")))
    check("Full and short route contain known unique scenes", all(len(order) == len(set(order))
          and set(order).issubset(public["scenes"]) for order in (public["main"], public["short"])))
    check("Every functional main scene retained", set(original_manager["main"]).issubset(public["main"]))
    check("Phase order is monotonic", [public["phaseMap"][s] for s in public["main"]]
          == sorted(public["phaseMap"][s] for s in public["main"]))
    check("Phase entry targets match phase mapping", all(public["phaseMap"][p[2]] == i for i, p in enumerate(public["phases"])))
    returns = []
    for gate, branches in original_manager["gates"].items():
        for branch in branches:
            valid = all(s in public["scenes"] and original["scenes"][s]["gate"] == gate for s in branch["scenes"])
            successors = public["main"][public["main"].index(gate) + 1:]
            returns.append({"branch": branch["id"], "gate": gate, "fullReturn": successors[0] if successors else None,
                            "shortReturn": next((s for s in successors if s in public["short"]), None), "valid": valid})
    check("All branches retain gates and have full/short continuation", all(r["valid"] and r["fullReturn"] and r["shortReturn"] for r in returns), returns)
    for slug, count in (("zhanna", 2), ("brand", 7)):
        graph = load(PACKAGE / "diagrams" / f"{slug}.json")
        xml = ET.parse(PACKAGE / "diagrams" / f"{slug}.drawio").getroot()
        check(f"{slug}: all pages and cell IDs retained", len(graph["pages"]) == len(xml.findall("diagram")) == count
              and all([c["id"] for c in p["cells"]] == [c.get("id") for c in x.findall(".//mxCell")]
                      for p, x in zip(graph["pages"], xml.findall("diagram"))))
        check(f"{slug}: embedded raster references use WebP", not re.search(r"data:image/(?:png|jpe?g)", ET.tostring(xml, encoding="unicode")))
    diagrams = {slug: load(PACKAGE / "diagrams" / f"{slug}.json") for slug in ("zhanna", "brand")}
    brand_pages = {p["name"]: {c["id"] for c in p["cells"]} for p in diagrams["brand"]["pages"]}
    structural_ids = {c["id"] for p in diagrams["zhanna"]["pages"] for c in p["cells"]}
    valid_provenance = True
    for item in private["provenance"].values():
        page = item.get("sourcePage")
        valid_provenance &= all(c in brand_pages.get(page, set()) for c in item.get("sourceCells", []))
        if item.get("structureCell"):
            valid_provenance &= item["structureCell"] in structural_ids
    check("Source cell references resolve", valid_provenance)
    photo_errors, original_errors = [], []
    for photo in manifest["photographs"]:
        path = STATIC / photo["path"]
        if not path.is_file() or path.suffix != ".webp" or digest(path) != photo["sha256"]:
            photo_errors.append(photo["path"])
            continue
        with Image.open(path) as image:
            image.load()
            if image.format != "WEBP" or max(image.size) > 1920 or list(image.size) != photo["dimensions"] or image.info.get("exif"):
                photo_errors.append(photo["path"])
        if args.source:
            for entry in photo["sources"]:
                if digest(args.source / entry["path"]) != photo["sourceSha256"]:
                    original_errors.append(entry["path"])
    check("Every WebP decodes, matches its hash, fits 1920px and has no EXIF", not photo_errors, photo_errors)
    check("Photo aliases and sections retained", sum(len(p["sources"]) for p in manifest["photographs"]) == manifest["summary"]["inputPhotographs"] == 120)
    check("All unique photographs are available in editor library", len(public["photoLibrary"]) == len(manifest["photographs"]) == 66)
    photo_ids = {p["id"] for p in public["photoLibrary"]}
    check("Curated photo references use stable known IDs", all(isinstance(p["photo"], str) and p["photo"] in photo_ids
          for p in list(source["scenes"].values()) + list(source["topics"].values()) + list(source.get("extraTopics", {}).values()) if "photo" in p))
    check("New photograph directories contain only WebP", all(p.suffix == ".webp" for p in (STATIC / "media" / "brand").iterdir()))
    for document in manifest["documents"]:
        check("Document retained: " + document["source"], digest(PACKAGE / document["path"]) == document["sha256"])
    if args.source:
        for graph in manifest["diagrams"]:
            if digest(args.source / graph["source"]) != graph["sha256"]:
                original_errors.append(graph["source"])
        check("All supplied original photographs and diagrams unchanged", not original_errors, original_errors)
    for archive in manifest.get("archives", []):
        check("Archive contains only already imported photos: " + archive["source"],
              archive["status"] == "all-photographs-already-imported" and all(any(
                  p["sourceSha256"] == entry["sourceSha256"] and p["path"] == entry["webpPath"]
                  for p in manifest["photographs"]) for entry in archive["entries"]))
        if args.source:
            check("Original archive unchanged: " + archive["source"], digest(args.source / archive["source"]) == archive["sha256"])
    for path in (STATIC / "index.html", STATIC / "client.html", PACKAGE / "photos.html"):
        parser = HTMLReferences()
        parser.feed(path.read_text(encoding="utf-8"))
        missing = [r for r in parser.references if r and not (path.parent / r).is_file()]
        # Root gallery references are checked against the canonical source before copying.
        if path.name == "photos.html":
            missing = [r for r in missing if not (STATIC / r.removeprefix("../../")).is_file()]
        check("HTML local references resolve: " + path.name, not missing, missing)
    index = (STATIC / "index.html").read_text(encoding="utf-8")
    client = (STATIC / "client.html").read_text(encoding="utf-8")
    check("Brand public data load before renderer in both views", all(t.index("brand-public.js") < t.index("show.js") for t in (index, client)))
    check("Manager guidance not loaded by client", "brand-manager.js" not in client and "story-manager.js" not in client and "manager-copy.js" not in client)
    check("New edition selectable", 'value="brand"' in index)

    def keys(item):
        if isinstance(item, dict):
            return set(item) | set().union(*(keys(v) for v in item.values()), set())
        if isinstance(item, list):
            return set().union(*(keys(v) for v in item), set())
        return set()

    check("Public data exclude private guidance and answer fields", not (keys(public) & {"cue", "action", "outcome", "proof", "fit", "notes", "answers", "before", "after"}))
    check("Compiled JavaScript data match JSON", initializer(STATIC / "brand-public.js") == public and initializer(STATIC / "brand-manager.js") == private)
    v8_path = PACKAGE / "verification-v8.json"
    if v8_path.exists():
        v8 = load(v8_path)
        check("Isolated V8 syntax and content function checks passed", all(c["passed"] for c in v8["syntax"] + v8["checks"]) and not v8["uncoveredVariants"])
        missing_assets = [asset for asset in v8["assets"] if not (STATIC / asset).is_file()]
        check("All images resolved by actual JavaScript helpers exist", not missing_assets, missing_assets)
    for card in public["companyCards"]:
        check("Company card asset exists: " + card["title"], (STATIC / "media" / card["image"]).is_file())
    shared = ROOT / "presentation-edits.json"
    shared_hash = digest(shared)
    editor = ROOT / "media" / "editor"
    editor_before = {p.relative_to(editor).as_posix(): digest(p) for p in editor.rglob("*") if p.is_file()} if editor.exists() else {}
    if args.sync_runtime and all(c["passed"] for c in checks):
        import shutil
        shutil.copyfile(shared, STATIC / "presentation-edits.json")
        if editor.exists():
            shutil.copytree(editor, STATIC / "media" / "editor", dirs_exist_ok=True)
        for path in STATIC.rglob("*"):
            if path.is_file() and path.relative_to(STATIC).as_posix() != "presentation-edits.json":
                target = ROOT / path.relative_to(STATIC)
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(path, target)
        check("Canonical runtime copied without losing shared JSON", digest(shared) == shared_hash)
        check("Published editor images preserved", all((editor / p).is_file() and digest(editor / p) == h for p, h in editor_before.items()))
    differences = [p.relative_to(STATIC).as_posix() for p in STATIC.rglob("*") if p.is_file()
                   and (not (ROOT / p.relative_to(STATIC)).is_file() or digest(p) != digest(ROOT / p.relative_to(STATIC)))]
    check("Root runtime matches canonical source", not differences, differences)
    report = {"date": "2026-12-01", "scope": "internal-content-integrity-only", "checks": checks,
              "passed": sum(c["passed"] for c in checks), "failed": sum(not c["passed"] for c in checks),
              "sharedEditsSha256": shared_hash, "summary": manifest["summary"],
              "notRun": ["npm run build", "npm run build:hugo", "npm run spec:validate", "npm test", "application DOM/browser execution", "Gemma first review", "team acceptance"],
              "providerRequests": 0}
    destination = PACKAGE / "verification.json"
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "failed": report["failed"], "report": str(destination.relative_to(ROOT))}, ensure_ascii=False))
    raise SystemExit(1 if report["failed"] else 0)


if __name__ == "__main__":
    main()
