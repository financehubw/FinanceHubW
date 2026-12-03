"""Download CC0 photoscanned materials and an HDRI from Poly Haven (Powered by Poly Haven) for the 3D sets.
Output: pbr/<slot>/{diff,nor,rough}.jpg, pbr/studio.hdr, pbr/credits.json."""
import json
import urllib.request
from pathlib import Path

API = "https://api.polyhaven.com"
UA = {"User-Agent": "FinanceHubW-documentary/1.0 (financehubw@gmail.com)"}
OUT = Path("pbr"); OUT.mkdir(exist_ok=True)
SLOTS = {"wood": ("textures", ["dark_wood", "wood_table", "wood_floor", "wood"]),
         "marble": ("textures", ["marble"]),
         "metal": ("textures", ["metal_plate", "rusty_metal", "metal"]),
         "concrete": ("textures", ["concrete_floor", "concrete"]),
         "plaster": ("textures", ["painted_plaster", "plaster", "wall"])}
MAPS = {"diff": ["Diffuse", "diff"], "nor": ["nor_gl", "Normal"], "rough": ["Rough", "rough"]}


def get(path):
    return json.loads(urllib.request.urlopen(urllib.request.Request(API + path, headers=UA), timeout=60).read())


def dl(url, dest):
    for k in range(4):
        try:
            dest.write_bytes(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()); return
        except Exception:
            if k == 3: raise


def main():
    credits = {}
    textures = get("/assets?t=textures")
    for slot, (_, keys) in SLOTS.items():
        aid = next((a for k in keys for a in sorted(textures) if a.startswith(k)), None)
        if not aid:
            print("no asset for", slot); continue
        files = get(f"/files/{aid}"); d = OUT / slot; d.mkdir(exist_ok=True)
        for mp, names in MAPS.items():
            for nm in names:
                try:
                    dl(files[nm]["2k"]["jpg"]["url"], d / f"{mp}.jpg"); break
                except KeyError:
                    continue
        credits[slot] = f"{textures[aid].get('name', aid)} (Poly Haven, CC0)"
        print("ok", slot, aid, flush=True)
    models = get("/assets?t=models")
    for slot, keys in {"lamp": ["desk_lamp"], "books": ["book_encyclopedia", "book"], "chair": ["armchair", "chair", "school_chair"],
                       "phone": ["rotary", "telephone", "phone"], "pen": ["fountain_pen", "pen", "pencil"],
                       "ashtray": ["ashtray"], "glass": ["whiskey", "glass"]}.items():
        aid = next((a for k in keys for a in sorted(models) if k in a.lower()), None)
        if not aid:
            print("no model for", slot); continue
        try:
            g = get(f"/files/{aid}")["gltf"]["1k"]["gltf"]; d = OUT / "models" / slot; d.mkdir(parents=True, exist_ok=True)
            dl(g["url"], d / "model.gltf")
            for rel, inc in g.get("include", {}).items():
                (d / rel).parent.mkdir(parents=True, exist_ok=True); dl(inc["url"], d / rel)
            credits[slot] = f"{models[aid].get('name', aid)} (Poly Haven, CC0)"; print("ok model", slot, aid, flush=True)
        except Exception as e:
            print("model failed", slot, aid, e)
    hdris = get("/assets?t=hdris&c=indoor")
    hid = next((h for h in sorted(hdris) if "studio" in h), sorted(hdris)[0])
    dl(get(f"/files/{hid}")["hdri"]["2k"]["hdr"]["url"], OUT / "studio.hdr")
    credits["hdri"] = f"{hdris[hid].get('name', hid)} (Poly Haven, CC0)"; print("ok hdri", hid)
    (OUT / "credits.json").write_text(json.dumps(credits, indent=1))


if __name__ == "__main__":
    main()
