"""Read the tagged sprite properties in this UE 5.8 checkpoint, without loading UE."""
import hashlib
import json
import struct
import sys
from pathlib import Path


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def field(data, names, field_name, types, tail):
    tag = struct.pack("<II", names.index(field_name), 0)
    for i, name in enumerate(types):
        tag += struct.pack("<III", names.index(name), 0, int(i + 1 < len(types)))
    tag += tail
    assert data.count(tag) == 1, field_name
    return data.index(tag) + len(tag)


def read_sprite(root, part, packages):
    name = part["id"]
    package = f"/Game/CoatHookS3Close/Parts/{name}/Frames/{name}"
    relative = "Content/" + package.removeprefix("/Game/") + ".uasset"
    path = root / "Project" / relative
    assert digest(path) == packages[relative]
    data = path.read_bytes()
    package_name = package.encode() + b"\0"
    pos = data.index(package_name)
    assert struct.unpack_from("<I", data, pos - 4)[0] == len(package_name)
    count, pos = struct.unpack_from("<II", data, pos + len(package_name) + 4)
    names = []
    for _ in range(count):
        size = struct.unpack_from("<i", data, pos)[0]
        assert size > 0 and data[pos + 3 + size] == 0
        names.append(data[pos + 4:pos + 3 + size].decode("ascii"))
        pos += 8 + size
    if name == "plate":
        flag_offset = field(data, names, "bSnapPivotToPixelGrid", ["BoolProperty"], struct.pack("<I", 0))
        flags = data[flag_offset]
        assert flags & 0x10 == 0, "Serialized snap is true"
    else:
        assert "bSnapPivotToPixelGrid" not in names
    vector_types = ["StructProperty", "Vector2D", "/Script/CoreUObject"]
    pivot = None
    pivot_pos = None
    if "CustomPivotPoint" in names:
        pivot_pos = field(data, names, "CustomPivotPoint", vector_types, struct.pack("<IB", 16, 8))
        pivot = list(struct.unpack_from("<dd", data, pivot_pos))
    baked_pos = field(data, names, "BakedRenderData",
                      ["ArrayProperty", "StructProperty", "Vector4", "/Script/CoreUObject"],
                      struct.pack("<IBI", 196, 8, 6))
    vertices = [struct.unpack_from("<4d", data, baked_pos + 32*i)[:2] for i in range(6)]
    xs, ys = zip(*vertices)
    effective = [0.0 - min(xs), max(ys)]
    desc_path = root / "rig" / (name + ".paper2dsprites")
    png_path = root / "rig" / (name + ".png")
    assert digest(desc_path) == part["sha256"]["paper2dsprites"]
    assert digest(png_path) == part["sha256"]["png"]
    desc = json.loads(desc_path.read_text())["frames"][name]
    box = desc["frame"]
    assert box["x"] == box["y"] == 0 and not desc["rotated"] and not desc["trimmed"]
    assert "pivot" not in desc
    assert (max(xs)-min(xs), max(ys)-min(ys)) == (box["w"], box["h"])
    assert len(set(vertices)) == 4
    assert pivot == effective or (pivot is None and effective == [0, 0])
    return dict(part=name, package=relative, sha256=packages[relative],
                descriptor_size=[box["w"],box["h"]], requested=part["pivot_px"],
                serialized_custom_pivot=pivot, pivot_payload_offset=pivot_pos,
                baked_vertices_offset=baked_pos, baked_vertices_xy=vertices,
                pivot_from_geometry=effective, snap_override_in_name_map=(name == 'plate'))



root = Path(__file__).resolve().parent
old = json.loads((root.parent/"editor-replan/run/build.json").read_text())["saved_packages"]
repair = json.loads((root/"run/repair.json").read_text())
packages = {p.relative_to(root/"Project").as_posix():digest(p)
            for p in (root/"Project/Content").rglob("*") if p.is_file()}
assert len(packages) == 38 and packages.keys() == old.keys()
assert [p for p in packages if packages[p] != old[p]] == [repair["package"]]
assert packages[repair["package"]] == repair["after_sha256"]
bindings = json.loads((root/"rig/bindings.json").read_text())
rows = [read_sprite(root, part, packages) for part in bindings["parts"]]
assert len(rows) == 9 and all(r["pivot_from_geometry"] == r["requested"] for r in rows)
plate = next(row for row in rows if row["part"] == "plate")
assert plate["serialized_custom_pivot"] == [836,470.5]
assert {y for x,y in plate["baked_vertices_xy"]} == {-470.5,470.5}
with (root/"run/verified-packages.json").open("x", encoding="utf8") as file:
    json.dump(dict(saved_packages=packages,unchanged_packages=37,parts=rows,repair=repair),file,indent=2)
