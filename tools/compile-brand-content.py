"""Compile the editable brand content package into public and manager-only data."""
from collections import defaultdict
from html import escape
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "content" / "brand-2026-12-01"
STATIC = ROOT / "outputs" / "eco-bunino-hugo" / "static"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def js_object(filename):
    text = (STATIC / filename).read_text(encoding="utf-8")
    return json.JSONDecoder().raw_decode(text.split("=", 1)[1].lstrip())[0]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main():
    copy = load(PACKAGE / "copy.json")
    manifest = load(PACKAGE / "manifest.json")
    original = js_object("story-public.js")
    original_manager = js_object("story-manager.js")
    photo_library = [{"id": "brand-" + p["sourceSha256"][:20], "file": p["path"][6:],
                      "label": " · ".join(dict.fromkeys(s["section"] for s in p["sources"])) + " · " + p["sources"][0]["description"],
                      "alt": p["sources"][0]["description"].split(" — ")[0].replace("_", ":"),
                      "sections": list(dict.fromkeys(s["section"] for s in p["sources"]))}
                     for p in manifest["photographs"]]
    scenes, cues, provenance = {}, {}, {}
    photos_by_id = {p["id"]: p for p in photo_library}

    def artwork(item, fallback=None):
        if "photo" not in item:
            return item.get("artwork", fallback)
        identifier = item["photo"]
        if isinstance(identifier, int):
            identifier = photo_library[identifier]["id"]
        if identifier not in photos_by_id:
            raise ValueError(f"Unknown photograph: {identifier}")
        return identifier

    for identifier, item in copy["scenes"].items():
        frame = {key: item[key] for key in ("title", "context", "captions")}
        if artwork(item):
            frame["artwork"] = artwork(item)
        frame["points"] = None
        scenes[identifier] = frame
        cues[identifier] = {"title": item["title"], "cue": "«" + item["context"] + "»",
            "action": item["action"], "outcome": item["outcome"],
            "proof": "Рабочая редакция по материалам пользователя. Проверяйте применимость к выбранному корпусу и лоту.",
            "seconds": original_manager["scenes"].get(identifier, {}).get("seconds", 20)}
        provenance[identifier] = {key: item[key] for key in ("stage", "sourcePage", "sourceCells", "structureCell") if key in item}
        provenance[identifier]["status"] = "adapted-draft"

    for identifier, branch in copy["branches"].items():
        assert len(branch["steps"]) == 4, identifier
        for step, values in enumerate(branch["steps"], 1):
            title, context, caption, visual, action = values
            scene_id = f"{identifier}.{step}"
            assert scene_id in original["scenes"], scene_id
            art = photo_library[visual]["id"] if isinstance(visual, int) else visual
            scenes[scene_id] = {"title": title, "context": context, "artwork": art, "captions": [caption], "points": None, "focus": 0}
            cues[scene_id] = {"title": title, "cue": "«" + context + "»", "action": action,
                "outcome": "Результат сохранен у менеджера; следующий шаг согласован или требует уточнения.",
                "proof": branch["proof"], "seconds": original_manager["scenes"][scene_id]["seconds"]}
            provenance[scene_id] = {"stage": branch["stage"], "sourcePage": branch.get("page"),
                "sourceCells": branch.get("sourceCells", []), "structureCell": branch.get("structureCell"),
                "status": "adapted-draft"}
    assert set(original["scenes"]).issubset(scenes), sorted(set(original["scenes"]) - scenes.keys())
    assert len(set(copy["main"])) == len(copy["main"])
    assert set(original_manager["main"]).issubset(copy["main"])
    assert set(copy["short"]).issubset(copy["main"])
    phase_map = {scene: phase for phase, ids in enumerate(copy["phaseScenes"]) for scene in ids}
    assert set(phase_map) == set(copy["main"])
    assert [phase_map[s] for s in copy["main"]] == sorted(phase_map[s] for s in copy["main"])
    topics = {}
    for key, item in (copy["topics"] | copy.get("extraTopics", {})).items():
        topics[key] = {"title": item["title"], "context": item["context"], "labels": item["captions"],
                       "artwork": artwork(item), "points": None}
    profiles = {key: {k: v for k, v in p.items() if k != "fit"} for key, p in copy["profiles"].items()}
    public = {"status": copy["status"], "scenes": scenes, "companyCards": copy["companyCards"],
              "topics": topics, "variantTopics": copy["variantTopics"], "profiles": profiles, "photoLibrary": photo_library,
              "main": copy["main"], "short": copy["short"], "phases": copy["phases"], "phaseMap": phase_map}
    private = {"scenes": cues, "profiles": {key: p["fit"] for key, p in copy["profiles"].items()}, "provenance": provenance}
    write_json(PACKAGE / "public.json", public)
    write_json(PACKAGE / "manager.json", private)
    (STATIC / "brand-public.js").write_text("// Generated by tools/compile-brand-content.py from the supplied source package.\nconst brandContent = " + json.dumps(public, ensure_ascii=False, indent=2) + ";\n" + '''
for (const photo of brandContent.photoLibrary) audienceArt[photo.id] = photo;
publicStory.phases = brandContent.phases;
publicStory.scenePhases = brandContent.phaseMap;
for (const [id, frame] of Object.entries(brandContent.scenes)) {
  if (!Object.hasOwn(publicStory.scenes, id)) {
    publicStory.scenes[id] = { id, context: frame.context };
    audienceScenes[id] = [frame.title, frame.artwork, frame.captions];
  }
}
function brandFrameFor(id, original, profile = "") {
  const content = brandContent.scenes[id];
  if (!content) return original;
  const frame = { ...original, ...content };
  const living = brandContent.profiles[profile];
  if (living && (id === "U09" || id === "U10")) {
    frame.title = living[id === "U09" ? "planTitle" : "lifeTitle"];
    frame.captions = living[id === "U09" ? "planLabels" : "lifeLabels"];
    frame.artwork = original.artwork;
    frame.points = original.points;
    if (id === "U10") frame.context = living.life;
  }
  return frame;
}
function brandVisualOption(id, index, original) {
  if (!original) return original;
  const topic = original.branch === "T02" ? "car" : original.branch === "T01" ? "transit" : original.topic || brandContent.variantTopics[id]?.[index];
  const content = brandContent.topics[topic];
  return content ? { ...original, ...content, label: undefined, revisedTitle: undefined, revisedContext: undefined } : original;
}
''', encoding="utf-8")
    (STATIC / "brand-manager.js").write_text("// Manager guidance is deliberately not loaded by client.html.\nconst brandManagerContent = " + json.dumps(private, ensure_ascii=False, indent=2) + ";\n" + '''
managerStory.main = brandContent.main;
managerStory.short = brandContent.short;
for (const [id, cue] of Object.entries(brandManagerContent.scenes)) {
  if (!Object.hasOwn(managerStory.scenes, id)) managerStory.scenes[id] = cue;
}
''', encoding="utf-8")
    # Readable complete edition, with source status and manager guidance separate.
    lines = ["# Рабочая редакция по материалам бренда", "", "Статус: черновик; браузерная, модельная и командная приемка не выполнены.", ""]
    opening = ["P01", "P02", "P03", "P04"]
    ordered = opening + copy["main"] + [s for s in scenes if s not in opening + copy["main"]]
    for identifier in ordered:
        frame, cue = scenes[identifier], cues[identifier]
        lines += [f"## {identifier} · стадия {provenance[identifier]['stage']} · {frame['title']}", "", frame["context"], "",
                  "Подписи: " + (" / ".join(frame["captions"]) or "отдельные карточки"), "", "Менеджеру: " + cue["action"], "", "Граница: " + cue["proof"], ""]
        if identifier == "P02":
            for card in public["companyCards"]:
                lines += ["### " + card["title"], "", card["caption"], "", card["description"], ""]
    lines += ["# Тематические варианты кадров", ""]
    for key, topic in topics.items():
        lines += [f"## {key} · {topic['title']}", "", topic["context"], "", "Подписи: " + " / ".join(topic["labels"]), ""]
    lines += ["# Восемь сценариев жизни", ""]
    for key, profile in copy["profiles"].items():
        lines += ["## " + key, "", "### " + profile["planTitle"], "", "Подписи к плану: " + " / ".join(profile["planLabels"]), "",
                  "### " + profile["lifeTitle"], "", profile["life"], "", "Подписи к сцене: " + " / ".join(profile["lifeLabels"]), "",
                  "Менеджеру: " + profile["fit"], ""]
    (PACKAGE / "COPY.md").write_text("\n".join(lines), encoding="utf-8")
    # The catalog preserves folder semantics while referencing each WebP once on disk.
    sections = defaultdict(list)
    for index, photograph in enumerate(manifest["photographs"]):
        for section in dict.fromkeys(s["section"] for s in photograph["sources"]):
            sections[section].append((index, photograph))
    page = ['<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Материалы по стадиям</title>',
        '<style>body{font:16px/1.5 system-ui;margin:32px;color:#152239;background:#f5f7fb}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}figure{background:white;margin:0;padding:12px;border-radius:12px}img{width:100%;height:180px;object-fit:contain}figcaption{overflow-wrap:anywhere}a{color:#2463d7}h2{margin-top:48px}</style>',
        '<h1>Фотографии по стадиям</h1><p>66 уникальных WebP. Описания взяты из названий файлов и папок; дата съемки не указана. Варианты с нанесением подписей сохранены отдельно.</p>']
    for section, photographs in sorted(sections.items()):
        page += ["<h2>" + escape(section) + "</h2><section>"]
        for index, photograph in photographs:
            names = list(dict.fromkeys(s["description"] for s in photograph["sources"] if s["section"] == section))
            url = "../../" + photograph["path"]
            page += ['<figure><a href="' + escape(url, quote=True) + '"><img loading="lazy" src="' + escape(url, quote=True) + '" alt="' + escape(names[0], quote=True) + '"></a><figcaption>' + str(index) + " · " + escape(" / ".join(names)) + "</figcaption></figure>"]
        page += ["</section>"]
    (PACKAGE / "photos.html").write_text("\n".join(page) + "</html>\n", encoding="utf-8")
    print(json.dumps({"clientFrames": len(scenes), "managerCues": len(cues), "mainFrames": len(copy["main"]),
                      "branches": len(copy["branches"]), "photoLibrary": len(photo_library)}, ensure_ascii=False))


if __name__ == "__main__":
    main()
