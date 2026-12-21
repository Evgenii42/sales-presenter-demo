"""Candidate for a released editor repair in an isolated project copy. No entry point."""
import hashlib
import json
from pathlib import Path


def repair_plate(ue, rig_part, original_build_receipt, project_copy):
    root = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if root != Path(project_copy).resolve() or root == Path(original_build_receipt).resolve().parents[1] / "Project":
        raise ValueError("A separate project copy must be active")
    receipt = json.loads(Path(original_build_receipt).read_text("utf-8"))
    package = "Content/CoatHookS3Close/Parts/plate/Frames/plate.uasset"
    path = root / package
    before = hashlib.sha256(path.read_bytes()).hexdigest()
    assert before == receipt["saved_packages"][package] == "0fd8c4d3830d5f971a36dd1f69530e5442da78045cbdf39931dd61387010d053"
    assert rig_part["id"] == "plate" and rig_part["pivot_px"] == [836, 470.5]
    sprite = ue.EditorAssetLibrary.load_asset("/Game/CoatHookS3Close/Parts/plate/Frames/plate")
    assert sprite.get_editor_property("pivot_mode") == ue.SpritePivotMode.CUSTOM
    pivot = sprite.get_editor_property("custom_pivot_point")
    assert (pivot.x, pivot.y) == (836, 471) and sprite.get_editor_property("snap_pivot_to_pixel_grid")
    sprite.set_editor_property("snap_pivot_to_pixel_grid", False)
    sprite.set_editor_property("custom_pivot_point", ue.Vector2D(*rig_part["pivot_px"]))
    pivot = sprite.get_editor_property("custom_pivot_point")
    assert (pivot.x, pivot.y) == tuple(rig_part["pivot_px"])
    assert not sprite.get_editor_property("snap_pivot_to_pixel_grid")
    assert ue.EditorAssetLibrary.save_loaded_asset(sprite, False)
    return {"package": package, "before_sha256": before, "after_sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
