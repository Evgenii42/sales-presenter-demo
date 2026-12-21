import json
import runpy
import traceback
from pathlib import Path
import unreal as ue

project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
home = project.parent
try:
    rig = json.loads((home / "rig/bindings.json").read_text("utf8"))
    part = next(p for p in rig["parts"] if p["id"] == "plate")
    candidate = runpy.run_path(str(home / "plate_pivot_candidate.py"))
    result = candidate["repair_plate"](ue, part, home.parent / "editor-replan/run/build.json", home / "Project")
    with (home / "run/repair.json").open("x", encoding="utf8") as file:
        json.dump(result, file, indent=2)
except Exception:
    (home / "run/repair-error.txt").write_text(traceback.format_exc(), "utf8")
    raise
