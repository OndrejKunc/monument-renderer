"""Download selected CC0 surface scans and lighting probes for Monument.
Source: Poly Haven, https://polyhaven.com/. Files are checked against the catalogue and cached.
"""

import json, sys, hashlib, time, urllib.request
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

PBR = Path(__file__).resolve().parents[1] / ".cache" / "pbr"
PBR.mkdir(exist_ok=True, parents=True)
AGENT = "Monument-Film-Renderer/2.1 (independent short film, material library)"


def file(key):
    return PBR / (key + ".json")


def get(url):
    for k in range(3):
        try:
            return urllib.request.urlopen(
                urllib.request.Request(url, headers={"User-Agent": AGENT}), timeout=75
            ).read()
        except Exception:
            if k == 2:
                raise
            time.sleep(0.65 * (2**k))


def fetch(params):
    key, kind, size = params
    path = PBR / (key + "_" + kind + "_" + size + (".hdr" if kind == "hdri" else ".jpg"))
    if path.exists():
        return path
    if not file(key).is_file():
        pay = get("https://api.polyhaven.com/files/" + key)
        if not pay.startswith(b"{"):
            raise RuntimeError("Invalid response")
        file(key).write_bytes(pay)
    opts = json.loads(file(key).read_bytes())
    layer = opts[kind][size]
    fmt = "hdr" if kind == "hdri" else "jpg" if "jpg" in layer else "png"
    src = layer[fmt]
    url = src["url"]
    assert url.startswith("https://dl.polyhaven.org/") or url.startswith(
        "https://dl.polyhaven.com/"
    )
    data = get(url)
    assert len(data) == src["size"] and hashlib.md5(data).hexdigest() == src["md5"]
    path.write_bytes(data)
    print(path.name, len(data), flush=True)
    return path


def scan(key, size="2k", kinds=("Diffuse", "nor_gl", "Rough", "Displacement")):
    return [fetch((key, kind, size)) for kind in kinds]


def sphere(key, size="2k"):
    return fetch((key, "hdri", size))


if __name__ == "__main__":
    todo = []
    for spec in sys.argv[1:]:
        task, key, size = spec.split(":")
        todo.append((task, key, size))

    def run(job):
        task, key, size = job
        try:
            if task == "light":
                sphere(key, size)
            else:
                scan(key, size)
        except Exception as e:
            print(key, type(e).__name__, e, flush=True)
            return False
        return True

    with ThreadPoolExecutor(4) as pool:
        result = list(pool.map(run, todo))
        if not all(result):
            sys.exit(1)
