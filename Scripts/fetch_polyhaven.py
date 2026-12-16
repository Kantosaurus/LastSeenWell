"""Download CC0 models (glTF, 1k textures) and surfaces (diffuse, DirectX normal, AO/rough/metal at 2k) from Poly Haven.
Runs outside Unreal: python3 -I Scripts/fetch_polyhaven.py OUT_DIR model:ceiling_fan surface:laminate_floor_02 ...
Then Scripts/import_polyhaven.py (LSW_PH=OUT_DIR) brings them into /Game/PolyHaven. Licence: CC0 (polyhaven.com/license)."""
import json
import os
import sys
import urllib.request

API = "https://api.polyhaven.com/files/"
UA = {"User-Agent": "lsw-asset-fetch"}


def get(url, path=None):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        data = r.read()
    if path is None:
        return data
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)


def model(out, asset):
    g = json.loads(get(API + asset))["gltf"]["1k"]["gltf"]
    root = os.path.join(out, "models", asset)
    get(g["url"], os.path.join(root, f"{asset}.gltf"))
    for rel, f in g["include"].items():
        if os.path.normpath(rel).startswith(".."):  # stay inside the asset's folder
            raise ValueError(f"{asset}: odd include path {rel}")
        get(f["url"], os.path.join(root, rel))


def surface(out, asset):
    files = json.loads(get(API + asset))
    for key, suffix in (("Diffuse", "B"), ("nor_dx", "N"), ("arm", "ORM")):
        get(files[key]["2k"]["jpg"]["url"], os.path.join(out, "surfaces", asset, f"T_{asset}_{suffix}.jpg"))


if __name__ == "__main__":
    out, items = sys.argv[1], sys.argv[2:]
    for item in items:
        kind, _, asset = item.partition(":")
        if os.path.isdir(os.path.join(out, kind + "s", asset)):
            continue
        try:
            {"model": model, "surface": surface}[kind](out, asset)
            print("ok", item, flush=True)
        except (KeyError, OSError) as e:  # e.g. an asset with no glTF build
            print("skip", item, repr(e), flush=True)
