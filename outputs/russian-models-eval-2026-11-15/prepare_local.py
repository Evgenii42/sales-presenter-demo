"""Download pinned official model distributions and a verified portable runtime."""
import concurrent.futures
import hashlib
import json
from pathlib import Path
import time
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent
ASSETS = [
    {
        "id": "llama.cpp-b12387-vulkan",
        "url": "https://github.com/ggml-org/llama.cpp/releases/download/b12387/llama-b12387-bin-win-vulkan-x64.zip",
        "file": ".runtime/llama-b12387-bin-win-vulkan-x64.zip",
        "sha256": "68462280e0801af67a5a02617cf155a0fa8018fd5f805b2285157b771c10da12",
        "bytes": 38119681,
    },
    {
        "id": "t-tech/T-lite-it-2.1",
        "revision": "fc10186e59064c2e74f59c3d5dbce233931b3b81",
        "url": "https://huggingface.co/t-tech/T-lite-it-2.1-GGUF/resolve/fc10186e59064c2e74f59c3d5dbce233931b3b81/T-lite-it-2.1-Q4_K_M.gguf",
        "file": ".models/T-lite-it-2.1-Q4_K_M.gguf",
        "sha256": "68c75f5940c36baca18113058ad3d55f6d1d3e1123a8053bb4bba8481805c960",
        "bytes": 5027750240,
    },
    {
        "id": "Vikhrmodels/QVikhr-3-8B-Instruction",
        "revision": "0014437899c19be34ec84d532912ea2dc5347489",
        "url": "https://huggingface.co/Vikhrmodels/QVikhr-3-8B-Instruction-GGUF/resolve/0014437899c19be34ec84d532912ea2dc5347489/QVikhr-3-8B-Instruction-Q4_K_M.gguf",
        "file": ".models/QVikhr-3-8B-Instruction-Q4_K_M.gguf",
        "sha256": "8763277edde614249a2fc7fb543f3122617a7c9eee5f5a8c7c2c741183ccd1a9",
        "bytes": 5027783552,
    },
]


def download(asset):
    path = ROOT / asset["file"]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.stat().st_size != asset["bytes"]:
        partial = path.with_suffix(path.suffix + ".part")
        with partial.open("wb") as target:
            target.truncate(asset["bytes"])
        chunk_size = 8 * 1024 * 1024

        def fetch(start):
            end = min(start + chunk_size, asset["bytes"]) - 1
            request = urllib.request.Request(asset["url"], headers={"Range": f"bytes={start}-{end}"})
            for attempt in range(3):
                try:
                    with urllib.request.urlopen(request, timeout=45) as response:
                        block = response.read()
                        if response.status != 206 or response.headers.get("Content-Range") != f"bytes {start}-{end}/{asset['bytes']}" or len(block) != end - start + 1:
                            raise ValueError("Invalid ranged response")
                    with partial.open("r+b") as target:
                        target.seek(start)
                        target.write(block)
                    return len(block)
                except Exception:
                    if attempt == 2:
                        raise

        size = 0
        last = time.monotonic()
        with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
            futures = [pool.submit(fetch, start) for start in range(0, asset["bytes"], chunk_size)]
            for future in concurrent.futures.as_completed(futures):
                size += future.result()
                if time.monotonic() - last > 15:
                    print(asset["id"], round(size / 1e9, 2), "GB downloaded", flush=True)
                    last = time.monotonic()
        partial.replace(path)
    h = hashlib.sha256()
    with path.open("rb") as source:
        while chunk := source.read(8 * 1024 * 1024):
            h.update(chunk)
    if h.hexdigest() != asset["sha256"]:
        raise ValueError("SHA256 mismatch: " + asset["id"])
    print(asset["id"], "verified", path.stat().st_size, flush=True)
    return {**asset, "verified_bytes": path.stat().st_size}


if __name__ == "__main__":
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(download, ASSETS))
    with zipfile.ZipFile(ROOT / ASSETS[0]["file"]) as archive:
        archive.extractall(ROOT / ".runtime/llama")
    (ROOT / "assets-manifest.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print("READY", flush=True)
