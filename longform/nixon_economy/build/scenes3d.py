"""Nixon documentary: realistic 3D scenes, modelled and animated by code (no AI, no stock).

    python longform/nixon_economy/build/scenes3d.py <clip> [frames] [samples] [res_pct]
    python longform/nixon_economy/build/scenes3d.py all

Clips (06_3d_scene_prompts.md):
  vault_aisle, bar_macro (3D-01) · globe_steady, globe_float (3D-02) · window (3D-03) · chain (3D-04)
  kitchen_1971, kitchen_1974 (3D-05) · livingroom (3D-06)
Output: build/out/3d/<clip>.mp4 (1920x1080 25 fps; rendered at res_pct of 1080p, every 2nd frame, interpolated).
Textures (world map from repo Natural Earth geojson, receipts, calendar, TV card) are drawn with Pillow.
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "longform" / "blender"))
from shots import add, aim, bevel, camera, light, mat, noise_mat  # noqa: E402

OUT = HERE / "out" / "3d"; TEX = HERE / "out" / "tex"
OUT.mkdir(parents=True, exist_ok=True); TEX.mkdir(parents=True, exist_ok=True)
FONTS = ROOT / "longform" / "fonts"
GOLD = (0.83, 0.62, 0.22, 1)
random.seed(7)


def font(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def reset(frames, res_pct):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end, sc.render.fps = 1, frames, 25
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, res_pct
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium Low Contrast"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.004, 0.004, 0.005, 1)
    return sc


def img_mat(name, path, emit=0.0, rough=0.7):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(str(path))
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def plane_img(path, loc, size, rot=(0, 0, 0), emit=0.0):
    im = Image.open(path); ar = im.width / im.height
    p = add("plane", loc, (size * ar / 2, size / 2, 1), rot, m=img_mat(Path(path).stem, path, emit))
    return p


def text3d(s, loc, size, m, rot=(math.pi / 2, 0, 0), extrude=0.002):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    t = bpy.context.active_object; t.data.body = s; t.data.size = size; t.data.extrude = extrude
    t.data.align_x = "CENTER"; t.data.materials.append(m)
    return t


# ------------------------------------------------------------------ textures
def tex_world():
    p = TEX / "world.png"
    if p.exists():
        return p
    W, H = 4096, 2048
    im = Image.new("RGB", (W, H), (6, 10, 18)); d = ImageDraw.Draw(im)
    gj = json.loads((ROOT / "longform" / "ne_countries.geojson").read_text())
    def xy(lon, lat): return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)
    for f in gj["features"]:
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for poly in polys:
            d.polygon([xy(*c[:2]) for c in poly[0]], fill=(34, 38, 40), outline=(70, 76, 80))
    im.save(p); return p


def tex_receipt(year):
    p = TEX / f"receipt_{year}.png"
    prices = {1971: [("MILK 1/2 GAL", .59), ("BREAD", .25), ("GROUND BEEF LB", .69), ("EGGS DOZ", .53), ("COFFEE LB", .91), ("SUGAR 5 LB", .69)],
              1974: [("MILK 1/2 GAL", .78), ("BREAD", .36), ("GROUND BEEF LB", .99), ("EGGS DOZ", .78), ("COFFEE LB", 1.32), ("SUGAR 5 LB", 2.05)]}[year]
    im = Image.new("RGB", (600, 1100), (236, 230, 214)); d = ImageDraw.Draw(im)
    f, fb = font("CourierPrime-Regular.ttf", 34), font("CourierPrime-Bold.ttf", 40)
    d.text((300, 60), "FOOD MART", font=fb, fill=(30, 28, 26), anchor="mm")
    d.text((300, 110), f"SAT  JUN 12  {year}", font=f, fill=(30, 28, 26), anchor="mm")
    y = 200
    for n, v in prices:
        d.text((40, y), n, font=f, fill=(40, 38, 36)); d.text((560, y), f"{v:.2f}", font=f, fill=(40, 38, 36), anchor="ra"); y += 70
    d.line((40, y + 10, 560, y + 10), fill=(60, 58, 54), width=3)
    d.text((40, y + 40), "TOTAL", font=fb, fill=(20, 20, 20)); d.text((560, y + 40), f"{sum(v for _, v in prices):.2f}", font=fb, fill=(20, 20, 20), anchor="ra")
    d.text((300, 1020), "ILLUSTRATIVE PRICES", font=font("CourierPrime-Regular.ttf", 24), fill=(120, 116, 108), anchor="mm")
    im.save(p); return p


def tex_calendar(year):
    p = TEX / f"cal_{year}.png"
    im = Image.new("RGB", (800, 1000), (232, 226, 210)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, 800, 220), fill=(150, 60, 40))
    d.text((400, 110), f"JUNE {year}", font=font("Oswald[wght].ttf", 110), fill=(245, 240, 228), anchor="mm")
    for r in range(5):
        for c in range(7):
            d.rectangle((40 + c * 104, 260 + r * 140, 136 + c * 104, 390 + r * 140), outline=(150, 140, 120), width=2)
            d.text((50 + c * 104, 268 + r * 140), str(r * 7 + c + 1) if r * 7 + c < 30 else "", font=font("Oswald[wght].ttf", 34), fill=(60, 56, 50))
    im.save(p); return p


def tex_tvcard():
    p = TEX / "tvcard.png"
    im = Image.new("RGB", (960, 720), (40, 44, 52)); d = ImageDraw.Draw(im)
    for r in range(320, 20, -30):
        d.ellipse((480 - r, 360 - r, 480 + r, 360 + r), outline=(90, 96, 104), width=3)
    d.text((480, 330), "SPECIAL REPORT", font=font("Oswald[wght].ttf", 96), fill=(225, 225, 215), anchor="mm")
    d.text((480, 430), "THE PRESIDENT", font=font("Oswald[wght].ttf", 60), fill=(190, 190, 182), anchor="mm")
    im.save(p); return p


# ------------------------------------------------------------------ scenes
def gold_bar(loc, rot=0.0, m=None):
    b = add("cube", loc, (0.125, 0.045, 0.022), (0, 0, rot), m=m); bevel(b, 0.006, 2)
    t = b.modifiers.new("t", "SIMPLE_DEFORM"); t.deform_method = "TAPER"; t.factor = -0.12; t.deform_axis = "Z"
    return b


def vault_aisle(n):
    bpy.context.scene.view_settings.exposure = -0.5
    gold = mat("gold", GOLD, metal=1, rough=0.28)
    steel = mat("steel", (0.32, 0.33, 0.35, 1), metal=1, rough=0.55)
    concrete = noise_mat("conc", (0.34, 0.33, 0.31, 1), 3, rough=0.9)
    add("plane", (0, 6, 0), (3, 14, 1), m=noise_mat("floor", (0.2, 0.2, 0.2, 1), 5, rough=0.6))
    add("plane", (0, 6, 3), (3, 14, 1), (math.pi, 0, 0), m=concrete)
    for side in (-1, 1):
        add("plane", (side * 2.2, 6, 1.5), (14, 1.5, 1), (math.pi / 2, 0, math.pi / 2), m=concrete)
        for k in range(8):
            y = k * 1.6
            for z in (0.35, 0.95, 1.55, 2.15):
                add("cube", (side * 1.7, y, z), (0.35, 0.75, 0.015), m=steel)
                if random.random() < (0.95 if k > 2 else 0.6):
                    for i in range(5):
                        for j in range(2):
                            gold_bar((side * 1.7 + (j - 0.5) * 0.3, y - 0.6 + i * 0.28, z + 0.04), 0, gold)
            add("cube", (side * 1.95, y + 0.78, 1.3), (0.04, 0.04, 1.3), m=steel)
    for k in range(6):
        l = light("AREA", (0, k * 2.4, 2.95), 55, (0.86, 0.93, 1.0), size=1.2, rot=(0, 0, 0))
        tube = add("cube", (0, k * 2.4, 2.97), (0.6, 0.04, 0.01), m=mat(f"tube{k}", (1, 1, 1, 1), emit=(0.85, 0.92, 1, 1), strength=6))
    add("plane", (0, 13.5, 1.5), (2.2, 1.5, 1), (math.pi / 2, 0, 0), m=concrete)
    camera([(1, (0, -2.0, 1.45)), (n, (0, 2.2, 1.35))], (0, 12, 1.2), lens=32, fstop=4)


def bar_macro(n):
    gold = mat("gold", GOLD, metal=1, rough=0.22)
    add("plane", (0, 0, 0), (4, 4, 1), m=noise_mat("felt", (0.04, 0.05, 0.045, 1), 60, rough=0.95))
    b = gold_bar((0, 0, 0.023), 0.15, gold); b.scale = (0.125, 0.045, 0.022)
    gold_bar((-0.1, 0.16, 0.023), 0.05, gold); gold_bar((0.2, -0.17, 0.023), -0.2, gold)
    stamp = mat("stamp", (0.6, 0.43, 0.14, 1), metal=1, rough=0.45)
    t1 = text3d("FINE GOLD  999.5", (0, 0, 0.0465), 0.018, stamp, rot=(0, 0, 0.15)); t1.data.extrude = 0.0004
    t2 = text3d("400 OZ   1949", (0.004, -0.024, 0.0465), 0.013, stamp, rot=(0, 0, 0.15)); t2.data.extrude = 0.0004
    k = light("AREA", (0.6, -0.5, 0.6), 60, (1, 0.9, 0.75), size=0.4); aim(k, (0, 0, 0))
    r = light("AREA", (-0.6, 0.4, 0.3), 25, (0.7, 0.8, 1), size=0.6); aim(r, (0, 0, 0))
    camera([(1, (0.08, -0.75, 0.38)), (n, (0.03, -0.55, 0.26))], (0, 0, 0.03), lens=85, fstop=5.6)


CITIES = {"New York": (-74, 40.7), "London": (-0.1, 51.5), "Frankfurt": (8.7, 50.1), "Tokyo": (139.7, 35.7),
          "Riyadh": (46.7, 24.7), "Zurich": (8.5, 47.4), "Paris": (2.35, 48.85)}


def sph(lon, lat, r):
    lo, la = math.radians(lon), math.radians(lat)
    return Vector((r * math.cos(la) * math.cos(lo), r * math.cos(la) * math.sin(lo), r * math.sin(la)))


def globe(n, floating=False):
    earth = add("uv_sphere", (0, 0, 0), (1, 1, 1), m=img_mat("earth", tex_world(), rough=0.8), segments=128, ring_count=64)
    bpy.ops.object.shade_smooth()
    earth.rotation_euler = (0, 0, math.radians(-90))
    earth.keyframe_insert("rotation_euler", frame=1)
    earth.rotation_euler = (0, 0, math.radians(-90 - 14)); earth.keyframe_insert("rotation_euler", frame=n)
    thread = mat("thread", GOLD, emit=(1, 0.72, 0.3, 1), strength=5)
    pairs = [("New York", "London"), ("New York", "Frankfurt"), ("New York", "Tokyo"), ("London", "Riyadh"),
             ("New York", "Zurich"), ("New York", "Paris"), ("Frankfurt", "Tokyo")]
    for i, (a, b) in enumerate(pairs):
        pa, pb = sph(*CITIES[a], 1.0), sph(*CITIES[b], 1.0)
        mid = (pa + pb) / 2; mid = mid.normalized() * (1.0 + 0.25 * (pa - pb).length)
        cu = bpy.data.curves.new(f"c{i}", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = 0.007
        sp = cu.splines.new("BEZIER"); sp.bezier_points.add(2)
        for k, pt in enumerate((pa, mid, pb)):
            bp = sp.bezier_points[k]; bp.co = pt; bp.handle_left_type = bp.handle_right_type = "AUTO"
        ob = bpy.data.objects.new(f"t{i}", cu); bpy.context.collection.objects.link(ob); cu.materials.append(thread)
        ob.parent = earth
        cu.bevel_factor_end = 0; cu.keyframe_insert("bevel_factor_end", frame=1 + i * 6)
        cu.bevel_factor_end = 1; cu.keyframe_insert("bevel_factor_end", frame=40 + i * 6)
        if floating:
            for f in range(50, n, 8):
                cu.bevel_depth = random.uniform(0.0015, 0.008); cu.keyframe_insert("bevel_depth", frame=f)
    for c, (lo, la) in CITIES.items():
        dot = add("uv_sphere", sph(lo, la, 1.003), (0.008, 0.008, 0.008), m=mat(f"d{c}", (1, 1, 1, 1), emit=(1, 0.85, 0.55, 1), strength=12), segments=12, ring_count=6)
        dot.parent = earth
    s = light("SUN", (5, -5, 3), 2.2, (1, 0.95, 0.9)); aim(s, (0, 0, 0))
    camera([(1, (0.9, -3.3, 1.3)), (n, (0.6, -3.0, 1.15))], (0, 0, 0.45), lens=50, fstop=8)


def globe_steady(n): globe(n, False)
def globe_float(n): globe(n, True)


def window(n):
    marble = noise_mat("marble", (0.72, 0.7, 0.66, 1), 2.5, rough=0.25)
    brass = mat("brass", (0.72, 0.55, 0.28, 1), metal=1, rough=0.35)
    wood = noise_mat("wood", (0.22, 0.12, 0.06, 1), 30, rough=0.5)
    add("cube", (-1.4, 0, 1.4), (0.9, 0.1, 1.4), m=marble); add("cube", (1.4, 0, 1.4), (0.9, 0.1, 1.4), m=marble)
    add("cube", (0, 0, 2.45), (0.5, 0.1, 0.35), m=marble)
    add("cube", (0, -0.35, 0.95), (2.4, 0.45, 0.05), m=wood)
    add("cube", (0, 0, 0.45), (2.4, 0.1, 0.5), m=marble)
    bpy.ops.object.empty_add(location=(0, -0.12, 2.1)); sh = bpy.context.active_object
    for i in range(11):
        bar = add("cylinder", (-0.45 + i * 0.09, -0.12, 1.55), (0.008, 0.008, 0.55), m=brass, vertices=12)
        bar.parent = sh; bar.matrix_parent_inverse = sh.matrix_world.inverted()
    for z in (1.05, 1.55, 2.05):
        rail = add("cube", (0, -0.12, z), (0.5, 0.012, 0.012), m=brass); rail.parent = sh; rail.matrix_parent_inverse = sh.matrix_world.inverted()
    sh.location.z = 2.1 + 1.1; sh.keyframe_insert("location", frame=1); sh.keyframe_insert("location", frame=int(n * 0.35))
    sh.location.z = 2.1; sh.keyframe_insert("location", frame=int(n * 0.55))
    note = mat("note", (0.44, 0.5, 0.4, 1), rough=0.8)
    for i in range(14):
        add("cube", (0.05 + random.uniform(-0.01, 0.01), -0.45, 1.0 + i * 0.0035), (0.078, 0.033, 0.0015), (0, 0, random.uniform(-0.05, 0.05)), m=note)
    gold_bar((0.1, 0.6, 1.05), 0.3, mat("gold", GOLD, metal=1, rough=0.25)).scale = (0.25, 0.09, 0.045)
    add("cube", (0.1, 0.6, 0.95), (0.4, 0.3, 0.05), m=wood)
    l = light("AREA", (0.3, 1.2, 2.0), 80, (1, 0.8, 0.55), size=0.6); aim(l, (0.1, 0.6, 1.0))
    k = light("AREA", (1.5, -2.5, 2.6), 70, (1, 0.92, 0.82), size=1.5); aim(k, (0, -0.3, 1.2))
    camera([(1, (0.55, -2.3, 1.35)), (n, (0.35, -1.9, 1.3))], (0.05, 0, 1.25), lens=45, fstop=2.8, focus=2.0)


def chain(n):
    plates = ["DM", "¥", "£", "FF", "LIT", "$"]
    brass = mat("brass", (0.62, 0.48, 0.25, 1), metal=1, rough=0.32)
    gold = mat("gold", GOLD, metal=1, rough=0.25)
    add("plane", (0, 0, 0), (8, 4, 1), m=noise_mat("desk", (0.06, 0.035, 0.02, 1), 25, rough=0.4))
    links = []
    for i, p in enumerate(plates):
        x = -2.0 + i * 0.6
        o = add("torus", (x, 0, 0.3), (1, 1, 1), (math.pi / 2, 0, (i % 2) * math.pi / 2), m=brass, major_radius=0.2, minor_radius=0.035)
        t = text3d(p, (x, -0.06, 0.03), 0.12, mat(f"pl{i}", (0.9, 0.85, 0.7, 1), rough=0.4), rot=(0, 0, 0), extrude=0.004)
        links.append(o)
    ingot = gold_bar((1.75, 0, 0.3), 0, gold); ingot.scale = (0.32, 0.12, 0.08)
    bolt = add("cylinder", (1.38, 0, 0.3), (0.03, 0.03, 0.12), (0, math.pi / 2, 0), m=brass)
    br = int(n * 0.35)
    for o in links + [bolt]:
        o.keyframe_insert("location", frame=br); o.keyframe_insert("rotation_euler", frame=br)
    for i, o in enumerate(links):
        o.location.y += random.uniform(-0.35, 0.35); o.location.z += random.uniform(0.0, 0.25); o.location.x -= 0.15 * (len(links) - i) / len(links)
        o.rotation_euler.z += random.uniform(-0.5, 0.5); o.keyframe_insert("location", frame=n); o.keyframe_insert("rotation_euler", frame=n)
    bolt.location.z = 0.04; bolt.keyframe_insert("location", frame=br + 12)
    lamp = light("SPOT", (0.6, -1.2, 2.2), 450, (1, 0.82, 0.58)); aim(lamp, (0, 0, 0.3)); lamp.data.spot_size = 1.0
    light("AREA", (-3, 2, 2), 40, (0.6, 0.7, 1), size=3)
    camera([(1, (-0.4, -3.0, 0.9)), (n, (0.4, -2.6, 0.75))], (0.2, 0, 0.3), lens=50, fstop=3.2)


def kitchen(n, year):
    bpy.context.scene.view_settings.exposure = -0.7
    formica = noise_mat("formica", (0.42, 0.33, 0.2, 1), 80, rough=0.45)
    add("cube", (0, 0, 0.74), (0.9, 0.6, 0.02), m=formica)
    add("plane", (0, 0, 0), (6, 6, 1), m=noise_mat("lino", (0.38, 0.33, 0.24, 1), 12, rough=0.6))
    add("plane", (0, 1.6, 1.5), (4, 1.5, 1), (math.pi / 2, 0, 0), m=noise_mat("wall", (0.42, 0.36, 0.24, 1), 8, rough=0.9))
    fr = add("cube", (1.45, 1.25, 0.85), (0.38, 0.35, 0.85), m=mat("fridge", (0.36, 0.42, 0.2, 1), rough=0.35)); bevel(fr, 0.04)
    plane_img(tex_receipt(year), (-0.15, -0.05, 0.762), 0.32, (0, 0, 0.12))
    plane_img(tex_calendar(year), (-0.6, 1.58, 1.45), 0.55, (math.pi / 2, 0, 0))
    pb = add("cube", (0.35, 0.1, 0.77), (0.08, 0.11, 0.008), (0, 0, -0.3), m=mat("passbook", (0.1, 0.18, 0.32, 1), rough=0.6))
    mug = add("cylinder", (0.55, -0.25, 0.8), (0.045, 0.045, 0.055), m=mat("mug", (0.85, 0.82, 0.75, 1), rough=0.3), vertices=32)
    keys = add("cube", (0.2, -0.35, 0.765), (0.04, 0.02, 0.004), m=mat("keys", (0.7, 0.7, 0.72, 1), metal=1, rough=0.3))
    win = light("AREA", (-2.2, -0.5, 2.0), 70, (1, 0.9, 0.75), size=2); aim(win, (0, 0, 0.75))
    fl = light("AREA", (0, 0, 2.4), 12, (0.95, 1, 0.9), size=1)
    camera([(1, (0.45, -1.25, 1.35)), (n, (0.25, -0.95, 1.2))], (-0.1, 0.0, 0.78), lens=40, fstop=2.8, focus=1.25)


def kitchen_1971(n): kitchen(n, 1971)
def kitchen_1974(n): kitchen(n, 1974)


def livingroom(n):
    panel = noise_mat("panel", (0.2, 0.11, 0.05, 1), 4, rough=0.55)
    add("plane", (0, 2.5, 1.5), (4, 1.5, 1), (math.pi / 2, 0, 0), m=panel)
    add("plane", (0, 0, 0), (6, 6, 1), m=noise_mat("carpet", (0.2, 0.16, 0.08, 1), 200, rough=1))
    cab = add("cube", (0, 2.1, 0.45), (0.55, 0.3, 0.45), m=noise_mat("tvwood", (0.16, 0.08, 0.035, 1), 20, rough=0.4)); bevel(cab, 0.02)
    scr = plane_img(tex_tvcard(), (0, 1.795, 0.6), 0.5, (math.pi / 2, 0, 0), emit=2.2)
    add("cube", (0, 1.79, 0.6), (0.37, 0.005, 0.28), m=mat("bezel", (0.02, 0.02, 0.02, 1), rough=0.3))
    sofa = mat("sofa", (0.18, 0.14, 0.1, 1), rough=0.9)
    add("cube", (0, -0.6, 0.35), (1.1, 0.4, 0.2), m=sofa); add("cube", (0, -0.95, 0.75), (1.1, 0.1, 0.4), m=sofa)
    for x in (-0.35, 0.3):
        h = add("uv_sphere", (x, -0.75, 1.05), (0.11, 0.12, 0.13), m=mat(f"head{x}", (0.02, 0.02, 0.02, 1), rough=1), segments=24, ring_count=12)
        add("cube", (x, -0.75, 0.75), (0.18, 0.1, 0.2), m=mat(f"body{x}", (0.03, 0.03, 0.03, 1), rough=1))
    glow = light("AREA", (0, 1.7, 0.6), 140, (0.75, 0.85, 1), size=0.6); aim(glow, (0, -1, 0.8))
    lamp = light("POINT", (-1.4, 1.2, 1.2), 160, (1, 0.7, 0.4))
    bpy.context.scene.view_settings.exposure = 0.6
    camera([(1, (0.35, -3.4, 1.95)), (n, (0.1, -2.8, 1.8))], (0, 1.8, 0.75), lens=35, fstop=2.8, focus=4.9)


CLIPS = {"vault_aisle": vault_aisle, "bar_macro": bar_macro, "globe_steady": globe_steady, "globe_float": globe_float,
         "window": window, "chain": chain, "kitchen_1971": kitchen_1971, "kitchen_1974": kitchen_1974, "livingroom": livingroom}


def render(clip, frames=200, samples=24, res_pct=50):
    sc = reset(frames, res_pct)
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    CLIPS[clip](frames)
    sc.frame_step = 2
    seq = OUT / f"{clip}_seq"
    import shutil; shutil.rmtree(seq, ignore_errors=True); seq.mkdir()
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = str(seq / "f_")
    bpy.ops.render.render(animation=True)
    # 12.5 fps PNGs -> 25 fps 1080p with motion interpolation, a touch of grain
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", "12.5", "-pattern_type", "glob", "-i", str(seq / "f_*.png"),
                    "-vf", "scale=1920:1080:flags=lanczos,minterpolate=fps=25:mi_mode=blend,noise=alls=6:allf=t,format=yuv420p",
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", str(OUT / f"{clip}.mp4")], check=True)


def still(clip, frame=150, samples=64, out=None):
    sc = reset(200, 100); sc.cycles.samples = samples; sc.cycles.use_denoising = True
    CLIPS[clip](200); sc.frame_set(frame)
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = str(out or (OUT / f"{clip}_still.png"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "still":
        still(a[1], *(int(x) for x in a[2:4])); sys.exit()
    names = list(CLIPS) if not a or a[0] == "all" else [a[0]]
    for c in names:
        if (OUT / f"{c}.mp4").exists() and (not a or a[0] == "all"):
            continue
        render(c, *(int(x) for x in a[1:4]))
        print("done", c, flush=True)
