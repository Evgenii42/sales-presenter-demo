import hashlib
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

home = Path(__file__).resolve().parent
project = home / "Project"
run = home / "run"
studio = home.parent
original = studio / "editor-replan"
editor = Path("C:/Program Files/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text("utf8"))


def record(name, data):
    with (run / name).open("x", encoding="utf8") as file:
        json.dump(data, file, indent=2)


def validated_config(path):
    data = path.read_bytes()
    prefix = data[:190]
    assert hashlib.sha256(prefix).hexdigest() == "d94dff03bdd0e14df50d5d1e9107813eeb8b0fa12206ae180ca292a1f360e3c5"
    extra = data[190:].strip()
    if extra:
        assert re.findall(rb"(?m)^\s*\[([^\]]+)\]", extra) == [b"/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings"]
        assert extra.startswith(b"[/Script/AndroidFileServerEditor.AndroidFileServerRuntimeSettings]")
    return prefix


def dispatch(stage):
    assert stage in ("repair", "render")
    frozen = load(home / "frozen.json")
    for path, digest in frozen.items():
        assert sha(home / path) == digest, path
    inputs = load(original / "inputs.json")
    for item in inputs["files"]:
        path = studio / item["path"]
        if path.name == "DefaultEngine.ini":
            validated_config(path)
        else:
            assert sha(path) == item["sha256"], path
    packages = load(original / "run/build.json")["saved_packages"]
    for path, digest in packages.items():
        assert sha(original / "Project" / path) == digest, path
    if stage == "render":
        disk = load(run / "verified-packages.json")
        assert len(disk["parts"]) == 9 and disk["unchanged_packages"] == 37
        packages = disk["saved_packages"]
    for path, digest in packages.items():
        assert sha(project / path) == digest, path
    config = project / "Config/DefaultEngine.ini"
    prefix = validated_config(config)
    if config.read_bytes() != prefix:
        config.write_bytes(prefix)
    assert not (run / (stage + "-dispatch.json")).exists()
    assert not (run / "frames").exists()
    argv = [editor.as_posix(), (project/"CoatHook.uproject").as_posix(), "-unattended", "-RenderOffscreen",
            "-NoTextureStreaming", "-NoSound", "-ExecutePythonScript="+(home / (stage+".py")).as_posix(),
            "-abslog="+(run / (stage+".log")).as_posix()]
    while True:
        values = subprocess.check_output(["nvidia-smi","--query-gpu=memory.free,utilization.gpu",
                                          "--format=csv,noheader,nounits"], text=True).strip()
        free, util = map(int, values.split(","))
        print(f"{stage}: free={free} MiB, utilization={util}%", flush=True)
        if free >= 6000 and util < 10:
            break
        time.sleep(20)
    record(stage+"-dispatch.json", dict(utc=datetime.now(timezone.utc).isoformat(), free_mib=free,
                                        utilization_percent=util, argv=argv, inputs_sha256=sha(home/"frozen.json"),
                                        config_normalized_sha256=sha(config)))
    result = subprocess.run(argv, cwd=home)
    record(stage+"-exit.json", {"returncode": result.returncode})
    result.check_returncode()
    if stage == "repair":
        assert (run/"repair.json").exists(), "Inspect repair-error.txt and repair.log"
    else:
        receipt = load(run/"frames/native-receipt.json")
        assert receipt["callback_success"] and receipt["files"] == [f"{i:04d}.png" for i in range(61)]


if __name__ == "__main__":
    dispatch(sys.argv[1])
