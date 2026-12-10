"""Story-specific 3D shots for the long-form documentaries, modelled, textured, lit and animated in Blender by code.

    python longform/blender/hero.py <shot> <out_dir> [frames] [samples] [variant]

Every shot has two camera variants (0 and 1) so the same model never appears twice the same way.
Look: dark, hazy, single motivated light source, warm practicals against a deep red rim, shallow depth of field.
Textures (banknotes, letters, ledgers, the globe) are drawn with Pillow at run time; nothing is downloaded.
"""
import json
import math
import os
import random
import sys
import tempfile

import bpy
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
from shots import add, aim, bevel, light, mat, noise_mat, reset  # noqa: E402

HERE = os.path.dirname(__file__)
TMP = tempfile.mkdtemp()
VAR = 0
FONTS = os.path.join(HERE, "..", "fonts")


# ------------------------------------------------------------------ helpers
def fnt(size, mono=False):
    for name in (["DejaVuSansMono.ttf", "consola.ttf"] if mono else []) + ["Oswald-Bold.ttf", "DejaVuSerif.ttf", "georgia.ttf", "DejaVuSans.ttf"]:
        for d in (FONTS, "/usr/share/fonts/truetype/dejavu", "C:/Windows/Fonts"):
            p = os.path.join(d, name)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def tex_mat(name, img_path, rough=0.6, metal=0.0, bump=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(img_path)
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump
        nt.links.new(t.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return m


PBR = os.environ.get("PBR_DIR", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pbr"))


def pbr(slot, name, scale=2.0, tint=None):
    """A photoscanned CC0 material (Poly Haven) if fetched, else None so the procedural version is used."""
    d = os.path.join(PBR, slot)
    if not os.path.exists(os.path.join(d, "diff.jpg")):
        return None
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    # world-space box projection: no stretching however an object was scaled
    tc = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale,) * 3
    nt.links.new(tc.outputs["Position"], mp.inputs["Vector"])
    def tex(f, non_color=False):
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(d, f))
        t.projection = "BOX"; t.projection_blend = 0.25
        if non_color: t.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    col = tex("diff.jpg").outputs["Color"]
    if tint:
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"; mix.inputs["Factor"].default_value = 0.6
        nt.links.new(col, mix.inputs[6]); mix.inputs[7].default_value = tint; col = mix.outputs[2]
    nt.links.new(col, b.inputs["Base Color"])
    if os.path.exists(os.path.join(d, "rough.jpg")):
        nt.links.new(tex("rough.jpg", True).outputs["Color"], b.inputs["Roughness"])
    if os.path.exists(os.path.join(d, "nor.jpg")):
        nm = nt.nodes.new("ShaderNodeNormalMap"); nt.links.new(tex("nor.jpg", True).outputs["Color"], nm.inputs["Color"])
        nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m


def prop(slot, loc, height, rot_z=0.0):
    """A CC0 photoscanned prop (Poly Haven glTF) scaled to `height` metres and set at `loc`; None if not fetched."""
    f = os.path.join(PBR, "models", slot, "model.gltf")
    if not os.path.exists(f):
        return None
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f)
    new = [o for o in bpy.data.objects if o not in before]
    bpy.ops.object.empty_add(location=(0, 0, 0)); root = bpy.context.active_object
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    if pts:
        h = max(p.z for p in pts) - min(p.z for p in pts) or 1
        k = height / h; root.scale = (k, k, k)
        root.location = (loc[0], loc[1], loc[2] - min(p.z for p in pts) * k)
    root.rotation_euler.z = rot_z
    return root


def wood(name="wood", base=(0.16, 0.07, 0.03, 1)):
    pm = pbr("wood", name, 1.5, tint=None if base == (0.16, 0.07, 0.03, 1) else base)
    if pm: return pm
    m = mat(name, base, rough=0.45); nt = m.node_tree
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 3; w.inputs["Distortion"].default_value = 6
    w.inputs["Detail"].default_value = 4
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = base
    ramp.color_ramp.elements[1].color = (base[0] * 1.9, base[1] * 1.9, base[2] * 1.9, 1)
    nt.links.new(w.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def marble(name="marble", base=(0.72, 0.7, 0.66, 1)):
    pm = pbr("marble", name, 0.4)
    if pm: return pm
    m = mat(name, base, rough=0.3); nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = 3; n.inputs["Detail"].default_value = 12
    n.inputs["Distortion"].default_value = 4
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.45; ramp.color_ramp.elements[0].color = (base[0] * .55, base[1] * .55, base[2] * .55, 1)
    ramp.color_ramp.elements[1].position = 0.55; ramp.color_ramp.elements[1].color = base
    nt.links.new(n.outputs["Fac"], ramp.inputs[0]); nt.links.new(ramp.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def haze(density=0.015, color=(0.8, 0.82, 0.9)):
    """Fill the scene with thin atmosphere so lights cut visible shafts."""
    w = bpy.context.scene.world; nt = w.node_tree
    hdr = os.path.join(PBR, "studio.hdr")
    if os.path.exists(hdr) and "Environment Texture" not in nt.nodes:   # real-world reflections, kept very dim
        env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdr)
        nt.links.new(env.outputs["Color"], nt.nodes["Background"].inputs["Color"])
        nt.nodes["Background"].inputs["Strength"].default_value = 0.06
    v = nt.nodes.new("ShaderNodeVolumeScatter"); v.inputs["Density"].default_value = density
    v.inputs["Color"].default_value = (*color, 1); v.inputs["Anisotropy"].default_value = 0.35
    nt.links.new(v.outputs[0], nt.nodes["World Output"].inputs["Volume"])


def spot(loc, target, energy, color=(1, 0.85, 0.65), size_deg=35, blend=0.4, radius=0.05):
    l = light("SPOT", loc, energy, color); l.data.spot_size = math.radians(size_deg); l.data.spot_blend = blend
    l.data.shadow_soft_size = radius; aim(l, target); return l


def cam(path, target, lens=50, fstop=2.0, focus_obj=None):
    """Camera move with eased keys and a faint handheld drift so it never feels computer-perfect."""
    p = list(path) if VAR == 0 else [(f, (-l[0], l[1], l[2] * 1.08)) for f, l in path][::-1]
    if VAR == 1:
        p = [(path[k][0], p[k][1]) for k in range(len(path))]
        lens = lens * 1.35
    bpy.ops.object.camera_add(location=p[0][1]); c = bpy.context.active_object; bpy.context.scene.camera = c
    c.data.lens = lens; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    bpy.ops.object.empty_add(location=target); tgt = bpy.context.active_object
    c.data.dof.focus_object = focus_obj or tgt
    tc = c.constraints.new("TRACK_TO"); tc.target = tgt; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
    n = bpy.context.scene.frame_end
    # Motivated cuts: every shot opens with a short settle out of a slight push, and ends accelerating in toward its
    # subject, so cut to cut the film keeps moving forward instead of stopping and starting.
    t = Vector(target)
    first, last = Vector(p[0][1]), Vector(p[-1][1])
    c.location = t + (first - t) * 1.07; c.keyframe_insert("location", frame=1)
    for f, loc in p:
        c.location = loc; c.keyframe_insert("location", frame=max(10, min(n - 14, f)))
    c.location = t + (last - t) * 0.93; c.keyframe_insert("location", frame=n)
    # Handheld: a faint, slow operator drift on top of the move (never shaky).
    for i in range(3):
        fc = c.animation_data.action.fcurves.find("location", index=i)
        if fc:
            md = fc.modifiers.new("NOISE"); md.scale = 45; md.strength = 0.012; md.phase = 11 * i + VAR * 5
    if focus_obj is None:
        # Rack focus: the lens finds the subject in the first second, like a focus puller would.
        bpy.ops.object.empty_add(location=target); fo = bpy.context.active_object
        back = (first - t).normalized() * 1.6
        fo.location = t + back; fo.keyframe_insert("location", frame=1)
        fo.location = t; fo.keyframe_insert("location", frame=20)
        c.data.dof.focus_object = fo
    rnd = random.Random(7 + VAR)
    for f in range(1, n + 1, 25):
        tgt.location = Vector(target) + Vector((rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), rnd.uniform(-.015, .015)))
        tgt.keyframe_insert("location", frame=f)
    return c


def floor(color=(0.025, 0.025, 0.028, 1), rough=0.4):
    pm = pbr("concrete", "floor", 0.35, tint=(color[0] * 8, color[1] * 8, color[2] * 8, 1))
    return add("plane", (0, 0, 0), (60, 60, 1), m=pm or mat("floor", color, rough=rough))


def img(name, w, h, draw):
    im = Image.new("RGB", (w, h)); draw(im, ImageDraw.Draw(im))
    p = os.path.join(TMP, name + ".png"); im.save(p); return p


def paper_bg(im, d, tone=(226, 218, 198)):
    d.rectangle((0, 0, *im.size), fill=tone)
    rnd = random.Random(1)
    for _ in range(im.size[0] * im.size[1] // 60):
        x, y = rnd.randrange(im.size[0]), rnd.randrange(im.size[1]); c = rnd.randint(-14, 6)
        d.point((x, y), fill=tuple(max(0, min(255, v + c)) for v in tone))


# ------------------------------------------------------------------ textures
def note_tex():
    """A stylised, clearly-not-real banknote (no portraits, no real security features)."""
    def draw(im, d):
        d.rectangle((0, 0, 1024, 470), fill=(176, 150, 170))
        for k in range(0, 1024, 6):
            d.line((k, 0, k + 200, 470), fill=(168, 140, 163))
        d.rectangle((24, 24, 1000, 446), outline=(92, 60, 88), width=6)
        d.ellipse((620, 110, 900, 390), outline=(110, 74, 104), width=10)
        for r in range(20, 130, 14):
            d.ellipse((760 - r, 250 - r, 760 + r, 250 + r), outline=(140, 104, 134), width=2)
        d.text((60, 60), "₹ 500", font=fnt(110), fill=(70, 40, 66))
        d.text((60, 330), "SPECIMEN · NOT LEGAL TENDER", font=fnt(34), fill=(90, 56, 84))
        d.text((780, 210), "500", font=fnt(70), fill=(80, 48, 76), anchor="mm")
    return img("note", 1024, 470, draw)


def letter_tex():
    def draw(im, d):
        paper_bg(im, d, (232, 228, 214))
        d.text((90, 80), "BY HAND · CONFIDENTIAL", font=fnt(30), fill=(120, 30, 30))
        d.line((90, 140, 934, 140), fill=(40, 40, 40), width=3)
        d.text((90, 170), "Ref. DBS / PCA / 2017", font=fnt(26, True), fill=(40, 40, 40))
        d.text((90, 260), "Subject: Prompt Corrective Action", font=fnt(34), fill=(20, 20, 20))
        rnd = random.Random(4); y = 340
        while y < 1250:
            w = rnd.randint(500, 840); d.rectangle((90, y, 90 + w, y + 12), fill=(70, 70, 70)); y += 34 + (40 if rnd.random() < .15 else 0)
        d.ellipse((700, 1150, 900, 1350), outline=(150, 30, 30), width=8)
    return img("letter", 1024, 1400, draw)


def ledger_tex():
    def draw(im, d):
        paper_bg(im, d, (230, 222, 196))
        for y in range(80, 1400, 36):
            d.line((0, y, 2048, y), fill=(150, 170, 190), width=2)
        for x in (120, 1024, 1144, 1760):
            d.line((x, 0, x, 1400), fill=(190, 80, 80), width=3)
        rnd = random.Random(9)
        for k, y in enumerate(range(96, 1380, 36)):
            for x0 in (140, 1164):
                d.rectangle((x0, y, x0 + rnd.randint(200, 560), y + 10), fill=(60, 60, 80))
                red = rnd.random() < .45
                txt = f"({rnd.randint(10, 999)},{rnd.randint(100, 999)})" if red else f"{rnd.randint(10, 999)},{rnd.randint(100, 999)}"
                d.text((x0 + 650, y - 10), txt, font=fnt(26, True), fill=(170, 20, 20) if red else (40, 40, 60))
    return img("ledger", 2048, 1400, draw)


def globe_tex():
    W, H = 4096, 2048
    im = Image.new("RGB", (W, H), (8, 14, 24)); d = ImageDraw.Draw(im)
    for x in range(0, W, W // 36):
        d.line((x, 0, x, H), fill=(18, 28, 44), width=2)
    for y in range(0, H, H // 18):
        d.line((0, y, W, y), fill=(18, 28, 44), width=2)
    gj = json.load(open(os.path.join(HERE, "..", "ne_countries.geojson")))

    def pts(ring):
        return [((lon + 180) / 360 * W, (90 - lat) / 180 * H) for lon, lat in ring]
    for f in gj["features"]:
        name = (f.get("properties") or {}).get("NAME") or (f.get("properties") or {}).get("name") or ""
        g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        col = (190, 30, 32) if name == "India" else (78, 84, 94)
        for poly in polys:
            if len(poly[0]) > 2:
                d.polygon(pts(poly[0]), fill=col, outline=(110, 116, 126))
    p = os.path.join(TMP, "globe.png"); im.save(p); return p


# ------------------------------------------------------------------ shots
def letter_desk(n):
    haze(0.02, (1, 0.9, 0.8))
    desk = add("cube", (0, 0, -0.05), (3, 2, 0.05), m=wood()); bevel(desk, 0.01)
    floor((0.01, 0.01, 0.012, 1))
    lt = add("plane", (0.1, -0.1, 0.004), (0.42, 0.575, 1), (0, 0, 0.12), m=tex_mat("letter", letter_tex(), 0.8, bump=0.02))
    env = add("cube", (-0.75, 0.35, 0.01), (0.55, 0.3, 0.006), (0, 0, -0.25), m=noise_mat("env", (0.7, 0.6, 0.42, 1), 60, 0.85))
    seal = add("cylinder", (-0.78, 0.33, 0.02), (0.07, 0.07, 0.008), m=mat("wax", (0.4, 0.03, 0.03, 1), rough=0.3))
    pen = add("cylinder", (0.65, -0.45, 0.02), (0.012, 0.012, 0.28), (math.pi / 2, 0, 0.6), m=mat("pen", (0.02, 0.02, 0.02, 1), 0.6, 0.2))
    glass = add("cylinder", (0.9, 0.55, 0.12), (0.09, 0.09, 0.12), m=mat("glass", (0.9, 0.95, 1, 1), rough=0.02))
    glass.active_material.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 1
    # desk lamp: a warm pool of light from top-left, red rim from behind
    spot((-1.4, -0.6, 1.6), (0.1, -0.1, 0), 260, (1, 0.78, 0.5), 50, 0.6, 0.15)
    rim = light("AREA", (1.5, 2.2, 1.2), 140, (1, 0.12, 0.08), 2); aim(rim, (0, 0, 0))
    cam([(1, (0.3, -1.6, 0.9)), (n, (0.15, -0.95, 0.55))], (0.1, -0.1, 0.02), 55, 1.8)


def notes_stack(n):
    haze(0.01)
    floor((0.03, 0.025, 0.022, 1), 0.5)
    nm = tex_mat("note", note_tex(), 0.7, bump=0.01)
    band = mat("band", (0.85, 0.82, 0.74, 1), rough=0.8)
    rnd = random.Random(3)
    for gx in range(-3, 4):
        for gy in range(-1, 5):
            h = rnd.randint(1, 6); x, y = gx * 0.78 + rnd.uniform(-.05, .05), gy * 0.42 + rnd.uniform(-.03, .03)
            r = rnd.uniform(-.12, .12)
            for k in range(h):
                b = add("cube", (x, y, 0.035 + k * 0.071), (0.34, 0.157, 0.034), (0, 0, r + rnd.uniform(-.03, .03)), m=nm)
                bevel(b, 0.006, 2)
                bb = add("cube", (x, y, 0.035 + k * 0.071), (0.05, 0.16, 0.036), (0, 0, b.rotation_euler[2]), m=band)
    spot((-2.5, -2, 3.2), (0, 0.6, 0), 900, (1, 0.85, 0.68), 40, 0.5, 0.3)
    rim = light("AREA", (2.5, 4, 1.5), 300, (1, 0.1, 0.07), 3); aim(rim, (0, 0.5, 0))
    cam([(1, (-2.2, -2.6, 0.7)), (n, (0.4, -2.3, 0.9))], (0, 0.3, 0.2), 50, 1.6)


def ledger_red(n):
    haze(0.012, (1, 0.9, 0.8))
    floor((0.012, 0.01, 0.01, 1))
    desk = add("cube", (0, 0, -0.05), (3, 2, 0.05), m=wood(base=(0.09, 0.04, 0.02, 1)))
    lm = tex_mat("ledger", ledger_tex(), 0.85, bump=0.015)
    pg = add("plane", (0, 0, 0.026), (0.74, 0.5, 1), m=lm)
    pg.modifiers.new("s", "SUBSURF")
    gut = add("cube", (0, 0, 0.027), (0.006, 0.5, 0.001), m=mat("gutter", (0.25, 0.22, 0.18, 1)))
    cover = add("cube", (0, 0, 0.012), (0.78, 0.53, 0.012), m=mat("cover", (0.06, 0.035, 0.025, 1), rough=0.6)); bevel(cover, 0.01)
    pen = add("cylinder", (0.5, -0.2, 0.06), (0.01, 0.01, 0.22), (math.pi / 2, 0, -0.9), m=mat("redpen", (0.5, 0.02, 0.02, 1), 0.4, 0.3))
    spot((1.2, -0.8, 1.5), (0, 0, 0), 220, (1, 0.8, 0.55), 45, 0.6, 0.1)
    rim = light("AREA", (-1.5, 1.8, 0.8), 90, (1, 0.12, 0.08), 2); aim(rim, (0, 0, 0))
    cam([(1, (-0.5, -1.0, 1.0)), (n, (0.35, -0.85, 0.85))], (0.1, 0.0, 0.03), 50, 2.2)


def bank_facade(n):
    haze(0.03, (0.6, 0.7, 0.9))
    floor((0.02, 0.02, 0.025, 1), 0.08)                  # wet street reflects the lights
    mb = marble(base=(0.8, 0.79, 0.76, 1)); dark = mat("dark", (0.02, 0.02, 0.022, 1), rough=0.7)
    for k in range(5):
        add("cube", (0, 1.0 + k * 0.18, 0.06 + k * 0.12), (5.6 - k * 0.1, 0.5, 0.06), m=mb)
    add("cube", (0, 3.4, 3.2), (5.2, 1.2, 3.2), m=dark)
    for x in [-4.2 + k * 1.2 for k in range(8)]:
        c = add("cylinder", (x, 2.0, 2.6), (0.24, 0.24, 2.0), m=mb, vertices=24); bevel(c, 0.02)
        add("cube", (x, 2.0, 0.66), (0.34, 0.34, 0.06), m=mb); add("cube", (x, 2.0, 4.66), (0.34, 0.34, 0.08), m=mb)
    add("cube", (0, 2.1, 5.05), (5.3, 0.7, 0.32), m=mb)
    pd = add("cylinder", (0, 2.1, 5.37), (1, 1, 1), (math.pi / 2, 0, 0), m=mb, vertices=3, radius=1, depth=1.2)
    pd.scale = (5.5, 0.55, 1.0); pd.rotation_euler = (math.pi / 2, 0, math.pi / 2 * 0) ; pd.location = (0, 2.1, 5.62)
    warm = mat("win", (1, 0.7, 0.4, 1), emit=(1, 0.62, 0.32, 1), strength=6)
    for x in (-3.0, -1.8, 1.8, 3.0):
        add("cube", (x, 2.25, 2.2), (0.32, 0.02, 0.9), m=warm)
    door = add("cube", (0, 2.25, 1.6), (0.5, 0.02, 0.95), m=mat("door", (0.6, 0.4, 0.2, 1), emit=(1, 0.55, 0.25, 1), strength=3))
    for x in (-6.5, 6.5):
        add("cylinder", (x, -1.5, 1.6), (0.05, 0.05, 1.6), m=dark)
        add("uv_sphere", (x, -1.5, 3.3), (0.16, 0.16, 0.16), m=mat("lamp", (1, 1, 1, 1), emit=(1, 0.8, 0.55, 1), strength=25))
        light("POINT", (x, -1.5, 3.3), 300, (1, 0.75, 0.45)).data.shadow_soft_size = 0.2
    moon = light("SUN", (0, 0, 10), 0.6, (0.5, 0.6, 1)); moon.rotation_euler = (0.9, 0.2, 2.6)
    rim = light("AREA", (6, 8, 6), 2500, (1, 0.1, 0.07), 6); aim(rim, (0, 2, 2))
    cam([(1, (-2.5, -11, 0.6)), (n, (1.0, -8.5, 1.8))], (0, 2, 3), 35, 4)


def counter_grille(n):
    haze(0.025, (1, 0.9, 0.75))
    floor((0.05, 0.03, 0.02, 1), 0.3)
    w = wood(base=(0.14, 0.06, 0.025, 1)); brass = mat("brass", (0.8, 0.55, 0.25, 1), metal=1, rough=0.3)
    add("cube", (0, 0, 0.55), (3.5, 0.35, 0.55), m=w)
    add("cube", (0, 0, 1.12), (3.6, 0.42, 0.03), m=marble(base=(0.4, 0.38, 0.35, 1)))
    for x in [-3.4 + k * 0.12 for k in range(58)]:
        if abs(x) > 0.5 or True:
            add("cylinder", (x, 0, 1.75), (0.01, 0.01, 0.6), m=brass, vertices=8)
    add("cube", (0, 0, 2.36), (3.6, 0.03, 0.02), m=brass); add("cube", (0, 0, 1.16), (3.6, 0.03, 0.015), m=brass)
    add("cube", (0, 0.03, 1.5), (0.4, 0.02, 0.3), m=mat("gap", (0.01, 0.01, 0.01, 1)))
    lamp_shade = add("cone", (0.9, 0.4, 2.0), (0.25, 0.25, 0.15), m=mat("shade", (0.05, 0.25, 0.08, 1), rough=0.3))
    spot((0.9, 0.4, 1.95), (0.9, 0.2, 1.1), 120, (1, 0.8, 0.5), 70, 0.7, 0.05)
    for k in range(5):
        add("cube", (-0.8 + k * 0.03, 0.1, 1.16 + k * 0.008), (0.2, 0.12, 0.004), (0, 0, k * 0.1), m=noise_mat(f"p{k}", (0.8, 0.76, 0.66, 1), 80))
    back = spot((-3, 3, 4), (0, 0, 1), 1200, (1, 0.85, 0.6), 25, 0.3, 0.05)
    rim = light("AREA", (3, 3, 2), 200, (1, 0.1, 0.07), 3); aim(rim, (0, 0, 1))
    cam([(1, (-1.8, -2.4, 1.6)), (n, (0.4, -2.1, 1.45))], (0, 0, 1.5), 45, 2.0)


def loan_files(n):
    haze(0.02, (0.85, 0.85, 0.9))
    floor((0.02, 0.02, 0.022, 1), 0.6)
    tones = [(0.55, 0.45, 0.3, 1), (0.6, 0.52, 0.36, 1), (0.48, 0.4, 0.28, 1)]
    mats = [noise_mat(f"f{k}", c, 30, 0.9) for k, c in enumerate(tones)]
    red = mat("tab", (0.6, 0.04, 0.04, 1), rough=0.5)
    rnd = random.Random(5)
    for row in range(-2, 3):
        for col in range(-4, 5):
            h = rnd.randint(8, 34); x, y = col * 0.75, row * 0.6 + rnd.uniform(-.05, .05)
            for k in range(h):
                f = add("cube", (x + rnd.uniform(-.025, .025), y + rnd.uniform(-.02, .02), 0.02 + k * 0.042),
                        (0.31, 0.22, 0.018), (0, 0, rnd.uniform(-.06, .06)), m=mats[rnd.randrange(3)])
                if rnd.random() < 0.14:
                    add("cube", (f.location.x + 0.31, f.location.y, f.location.z), (0.03, 0.06, 0.014), m=red)
    for x in (-3, 0, 3):
        spot((x, -1, 4.5), (x, 0.5, 0), 500, (1, 0.9, 0.75), 30, 0.4, 0.05)
    rim = light("AREA", (0, 5, 2), 600, (1, 0.1, 0.07), 6); aim(rim, (0, 0, 0.6))
    cam([(1, (-3.6, -3.0, 1.1)), (n, (2.6, -3.2, 1.3))], (0, 0, 0.8), 40, 2.2)


def diamond(n):
    floor((0.004, 0.004, 0.005, 1), 0.9)
    velvet = mat("velvet", (0.12, 0.01, 0.015, 1), rough=1)
    add("cylinder", (0, 0, 0.05), (2.5, 2.5, 0.05), m=velvet, vertices=64)
    gem = mat("gem", (1, 1, 1, 1), rough=0.0); b = gem.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1; b.inputs["IOR"].default_value = 2.42
    top = add("cone", (0, 0, 0.62), (0.5, 0.5, 0.12), m=gem, vertices=16, radius2=0.3)
    bot = add("cone", (0, 0, 0.3), (0.5, 0.5, 0.2), (math.pi, 0, 0), m=gem, vertices=16)
    bpy.ops.object.empty_add(location=(0, 0, 0.45)); piv = bpy.context.active_object
    for o in (top, bot):
        o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
        o.modifiers.new("e", "EDGE_SPLIT")
    piv.rotation_euler = (0, 0, 0); piv.keyframe_insert("rotation_euler", frame=1)
    piv.rotation_euler = (0, 0, math.pi * 0.7); piv.keyframe_insert("rotation_euler", frame=n)
    for k in range(3):
        a = k * 2.1
        spot((math.cos(a) * 2, math.sin(a) * 2, 2.5), (0, 0, 0.45), 400, [(1, 1, 1), (1, 0.85, 0.7), (0.7, 0.8, 1)][k], 12, 0.2, 0.01)
    rim = light("AREA", (0, 3, 1), 80, (1, 0.1, 0.07), 2); aim(rim, (0, 0, 0.4))
    cam([(1, (0, -3.2, 1.3)), (n, (0.4, -2.6, 1.0))], (0, 0, 0.45), 70, 4)


def passport(n):
    haze(0.015, (0.8, 0.85, 1))
    floor((0.01, 0.01, 0.012, 1))
    add("cube", (0, 0, -0.03), (2, 1.4, 0.03), m=mat("table", (0.03, 0.03, 0.035, 1), rough=0.15))
    pp = add("cube", (-0.15, 0, 0.012), (0.17, 0.125, 0.012), (0, 0, 0.2), m=mat("pp", (0.06, 0.1, 0.28, 1), rough=0.6)); bevel(pp, 0.008)
    em = add("cylinder", (-0.15, 0, 0.025), (0.05, 0.05, 0.001), m=mat("emb", (0.7, 0.55, 0.25, 1), metal=1, rough=0.35))
    def bp(im, d):
        paper_bg(im, d, (238, 238, 232))
        d.text((40, 30), "BOARDING PASS", font=fnt(54), fill=(30, 30, 40))
        d.text((40, 130), "BOM  >>  ---", font=fnt(90), fill=(20, 20, 30))
        d.text((40, 270), "GATE 7   SEAT 2A   ONE WAY", font=fnt(40, True), fill=(80, 80, 90))
        for k in range(0, 900, 14):
            d.rectangle((40 + k, 360, 40 + k + random.Random(k).randint(2, 8), 440), fill=(20, 20, 20))
    add("plane", (0.22, 0.12, 0.026), (0.3, 0.14, 1), (0, 0, -0.15), m=tex_mat("bp", img("bp", 1000, 470, bp), 0.8))
    win = light("AREA", (2.5, 2, 1.2), 300, (0.6, 0.72, 1), 3); aim(win, (0, 0, 0))
    spot((-1.5, -1, 1.6), (0, 0, 0), 120, (1, 0.8, 0.55), 40, 0.6, 0.1)
    rim = light("AREA", (-2, 2, 0.8), 80, (1, 0.1, 0.07), 2); aim(rim, (0, 0, 0))
    cam([(1, (-0.5, -0.9, 0.5)), (n, (0.1, -0.7, 0.32))], (0.05, 0.05, 0.02), 60, 1.8)


def stamp(n):
    haze(0.01)
    floor((0.012, 0.012, 0.014, 1))
    add("cube", (0, 0, -0.03), (2, 1.4, 0.03), m=wood(base=(0.1, 0.05, 0.025, 1)))
    def doc(im, d):
        paper_bg(im, d, (230, 224, 208)); rnd = random.Random(2); y = 120
        d.text((70, 40), "LOAN ACCOUNT REVIEW", font=fnt(48), fill=(30, 30, 30))
        while y < 1250:
            d.rectangle((70, y, 70 + rnd.randint(400, 820), y + 12), fill=(80, 80, 80)); y += 34
    pmat = tex_mat("doc", img("doc", 1000, 1300, doc), 0.85)
    add("plane", (0, 0, 0.002), (0.4, 0.52, 1), (0, 0, 0.05), m=pmat)
    def stp(im, d):
        d.rectangle((0, 0, 600, 240), fill=(0, 0, 0, 0))
        d.rectangle((14, 14, 586, 226), outline=(160, 14, 20, 235), width=16)
        d.text((300, 122), "NPA", font=fnt(150), fill=(160, 14, 20, 235), anchor="mm")
    im = Image.new("RGBA", (600, 240)); stp(im, ImageDraw.Draw(im)); sp = os.path.join(TMP, "stamp.png"); im.save(sp)
    ink = tex_mat("ink", sp, 0.7); nt = ink.node_tree
    nt.links.new(nt.nodes["Image Texture"].outputs["Alpha"], nt.nodes["Principled BSDF"].inputs["Alpha"]); ink.blend_method = "BLEND"
    mark = add("plane", (0.05, -0.1, 0.004), (0.001, 0.001, 1), (0, 0, -0.2), m=ink)
    handle = add("cylinder", (0.05, -0.1, 0.5), (0.05, 0.05, 0.12), m=wood(base=(0.2, 0.09, 0.04, 1)))
    knob = add("uv_sphere", (0.05, -0.1, 0.66), (0.08, 0.08, 0.07), m=handle.active_material)
    base = add("cube", (0.05, -0.1, 0.36), (0.22, 0.09, 0.03), (0, 0, -0.2), m=mat("rubber", (0.05, 0.05, 0.05, 1), rough=0.8))
    bpy.ops.object.empty_add(location=(0.05, -0.1, 0.36)); rig = bpy.context.active_object
    for o in (handle, knob, base):
        o.parent = rig; o.matrix_parent_inverse = rig.matrix_world.inverted()
    hit = int(n * 0.42)
    for f, z in [(1, 0.25), (hit - 10, 0.15), (hit, -0.33), (hit + 6, -0.31), (hit + 30, 0.2), (n, 0.3)]:
        rig.location = (0.05, -0.1, 0.36 + z); rig.keyframe_insert("location", frame=f)
    for f, s in [(1, 0.001), (hit - 1, 0.001), (hit, 1)]:
        mark.scale = (0.21 * s, 0.085 * s, 1); mark.keyframe_insert("scale", frame=f)
    spot((-1.2, -1, 1.8), (0, 0, 0), 260, (1, 0.82, 0.6), 40, 0.5, 0.1)
    rim = light("AREA", (1.5, 1.5, 1), 120, (1, 0.1, 0.07), 2); aim(rim, (0, 0, 0))
    cam([(1, (0.0, -1.3, 0.9)), (n, (0.2, -1.0, 0.75))], (0.05, -0.08, 0.05), 50, 2.4)


def courtroom(n):
    haze(0.018, (1, 0.92, 0.8))
    floor((0.06, 0.035, 0.02, 1), 0.25)
    w = wood(base=(0.12, 0.05, 0.02, 1))
    add("cube", (0, 3, 0.8), (3, 0.6, 0.8), m=w); add("cube", (0, 3.3, 1.9), (3.2, 0.3, 0.12), m=w)
    add("cube", (0, 4.5, 4), (8, 0.2, 4), m=mat("wall", (0.18, 0.15, 0.12, 1), rough=0.8))
    for x in (-5, -2.5, 2.5, 5):
        add("cube", (x, 4.38, 3.4), (0.7, 0.05, 1.8), m=mat("w", (1, 0.9, 0.7, 1), emit=(1, 0.88, 0.65, 1), strength=1.5))
    for x in (-3, 0, 3):
        add("cube", (x, 0.5, 0.5), (1.2, 0.15, 0.5), m=w); add("cube", (x, 0.75, 1.0), (1.2, 0.05, 0.5), m=w)
    g_head = add("cylinder", (0.4, 2.6, 1.72), (0.07, 0.07, 0.18), (0, math.pi / 2, 0.3), m=w)
    g_h = add("cylinder", (0.4, 2.45, 1.67), (0.015, 0.015, 0.25), (math.pi / 2, 0, 0.3), m=w)
    add("cylinder", (0.2, 2.55, 1.63), (0.12, 0.12, 0.03), m=w)
    for x in (-5, -2.5, 2.5, 5):
        wl = light("AREA", (x, 4.2, 3.4), 220, (1, 0.88, 0.65), 1.2); aim(wl, (x * 0.4, 0, 0.5))
    fill = light("AREA", (0, -4, 4), 150, (0.8, 0.85, 1), 6); aim(fill, (0, 2, 1))
    rim = light("AREA", (-4, 0, 3), 300, (1, 0.1, 0.07), 4); aim(rim, (0, 2.5, 1.5))
    cam([(1, (-1.5, -4.5, 1.3)), (n, (0.6, -2.5, 1.5))], (0.3, 2.6, 1.6), 40, 2.0)


def cell_shadow(n):
    haze(0.05, (0.85, 0.88, 1))
    floor((0.05, 0.05, 0.055, 1), 0.7)
    add("cube", (0, 3, 3), (6, 0.1, 3), m=noise_mat("plaster", (0.3, 0.3, 0.31, 1), 6, 0.9))
    add("cube", (-3, 0, 3), (0.1, 6, 3), m=noise_mat("plaster2", (0.25, 0.25, 0.26, 1), 6, 0.9))
    iron = mat("iron", (0.03, 0.03, 0.03, 1), metal=0.8, rough=0.5)
    for k in range(-6, 7):
        add("cylinder", (k * 0.22, -3, 2.0), (0.02, 0.02, 0.6), m=iron)
    add("cube", (0, -3, 2.6), (1.5, 0.04, 0.03), m=iron); add("cube", (0, -3, 1.4), (1.5, 0.04, 0.03), m=iron)
    hole = add("cube", (0, -3.05, 2.0), (6, 0.05, 2), m=mat("wallf", (0.01, 0.01, 0.01, 1)))   # window wall; bars cut the light
    bool_ = add("cube", (0, -3.05, 2.0), (1.45, 0.2, 0.58))
    md = hole.modifiers.new("h", "BOOLEAN"); md.object = bool_; md.operation = "DIFFERENCE"; bool_.hide_render = True
    sun = light("SUN", (0, -8, 6), 5, (0.8, 0.86, 1)); sun.rotation_euler = (math.radians(55), 0, 0); sun.data.angle = 0.01
    for f, r in [(1, 55), (n, 50)]:
        sun.rotation_euler = (math.radians(r), 0, math.radians(8)); sun.keyframe_insert("rotation_euler", frame=f)
    rim = light("AREA", (2, 1, 0.5), 60, (1, 0.1, 0.07), 2); aim(rim, (0, 3, 1))
    cam([(1, (2.2, -2.0, 1.4)), (n, (1.4, -1.6, 1.6))], (-0.4, 2.9, 1.5), 28, 5)


def globe(n):
    bpy.context.scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.002, 0.002, 0.004, 1)
    gm = tex_mat("globe", globe_tex(), 0.5)
    g = add("uv_sphere", (0, 0, 0), (1.5, 1.5, 1.5), m=gm, segments=96, ring_count=48)
    bpy.ops.object.shade_smooth()
    atm = mat("atm", (0.3, 0.5, 1, 1), rough=0.1); atm.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.08
    atm.blend_method = "BLEND"; add("uv_sphere", (0, 0, 0), (1.55, 1.55, 1.55), m=atm, segments=64, ring_count=32)
    # India sits at lon 78: turn so it ends facing the camera (-Y)
    end = math.pi
    for f, a in [(1, end + 0.9), (n, end)]:
        g.rotation_euler = (math.radians(-12), 0, a); g.keyframe_insert("rotation_euler", frame=f)
    sun = light("SUN", (0, 0, 5), 3, (1, 0.95, 0.9)); sun.rotation_euler = (math.radians(70), 0, math.radians(-60))
    rim = light("AREA", (3, 3, 1), 600, (1, 0.12, 0.08), 4); aim(rim, (0, 0, 0))
    cam([(1, (0, -9.5, 1.0)), (n, (0, -7.0, 0.8))], (0, 0, 0.2), 50, 10)


def chart_crash(n):
    haze(0.012, (0.8, 0.8, 0.9))
    floor((0.012, 0.012, 0.014, 1), 0.2)
    vals = [4.2, 4.0, 3.6, 3.1, 2.2, 1.3, 0.6]
    grey = mat("bar", (0.5, 0.5, 0.52, 1), rough=0.35); red = mat("red", (0.6, 0.03, 0.03, 1), rough=0.3,
                                                                    emit=(1, 0.05, 0.03, 1), strength=0.4)
    for k, v in enumerate(vals):
        b = add("cube", (k * 0.9 - 2.7, 0, 0), (0.32, 0.32, 1), m=red if k >= 4 else grey); bevel(b, 0.02)
        st = int(1 + k * n * 0.07); en = st + int(n * 0.25)
        b.scale.z = 0.001; b.location.z = 0; b.keyframe_insert("scale", frame=st); b.keyframe_insert("location", frame=st)
        b.scale.z = v / 2; b.location.z = v / 2; b.keyframe_insert("scale", frame=en); b.keyframe_insert("location", frame=en)
    for k in range(6):
        add("cube", (0, 0.6, k * 0.8), (3.4, 0.005, 0.004), m=mat(f"g{k}", (0.2, 0.2, 0.22, 1), emit=(0.3, 0.3, 0.35, 1), strength=0.3))
    spot((-3, -3, 6), (0, 0, 1), 1200, (1, 0.92, 0.82), 40, 0.5, 0.3)
    rim = light("AREA", (4, 3, 2), 500, (1, 0.1, 0.07), 4); aim(rim, (0, 0, 1))
    cam([(1, (-4.5, -6, 2.5)), (n, (-1.2, -6.4, 2.0))], (0, 0, 1.4), 40, 3)


def vault_door(n):
    haze(0.025, (0.8, 0.85, 1))
    floor((0.02, 0.02, 0.022, 1), 0.3)
    steel = mat("steel", (0.55, 0.56, 0.58, 1), metal=1, rough=0.32); dark = mat("vwall", (0.05, 0.05, 0.055, 1), rough=0.6)
    wall = add("cube", (0, 0.4, 2), (5, 0.4, 2), m=dark)
    hole = add("cylinder", (0, 0.4, 1.8), (1.45, 1.45, 0.6), (math.pi / 2, 0, 0)); hole.hide_render = True
    md = wall.modifiers.new("h", "BOOLEAN"); md.object = hole; md.operation = "DIFFERENCE"
    bpy.ops.object.empty_add(location=(1.45, 0, 1.8)); hinge = bpy.context.active_object
    door = add("cylinder", (0, 0, 1.8), (1.4, 1.4, 0.32), (math.pi / 2, 0, 0), m=steel, vertices=64); bevel(door, 0.03)
    rings = [add("torus", (0, -0.33, 1.8), (1, 1, 1), (math.pi / 2, 0, 0), m=steel, major_radius=r, minor_radius=0.03) for r in (0.6, 1.1)]
    wheel = add("torus", (0, -0.42, 1.8), (1, 1, 1), (math.pi / 2, 0, 0), m=steel, major_radius=0.35, minor_radius=0.035)
    spokes = [add("cylinder", (0, -0.42, 1.8), (0.02, 0.02, 0.35), (0, a, 0), m=steel) for a in (0, math.pi / 3, 2 * math.pi / 3)]
    bolts = []
    for k in range(12):
        a = k * math.pi / 6
        bolts.append(add("cylinder", (math.cos(a) * 1.25, 0, 1.8 + math.sin(a) * 1.25), (0.07, 0.07, 0.25), (0, -a + math.pi / 2, 0), m=steel))
    for o in [door, *rings, wheel, *spokes, *bolts]:
        o.parent = hinge; o.matrix_parent_inverse = hinge.matrix_world.inverted()
    bpy.ops.object.empty_add(location=(0, -0.42, 1.8)); wpiv = bpy.context.active_object
    wpiv.parent = hinge; wpiv.matrix_parent_inverse = hinge.matrix_world.inverted()
    for o in [wheel, *spokes]:
        o.parent = wpiv; o.matrix_parent_inverse = wpiv.matrix_world.inverted()
    for f, a in [(1, 0), (int(n * 0.4), math.pi * 1.5)]:
        wpiv.rotation_euler = (0, a, 0); wpiv.keyframe_insert("rotation_euler", frame=f)
    for f, a in [(1, 0), (int(n * 0.45), 0), (n, -math.radians(70))]:
        hinge.rotation_euler = (0, 0, a); hinge.keyframe_insert("rotation_euler", frame=f)
    inside = light("AREA", (0, 2, 1.8), 900, (1, 0.75, 0.45), 2); aim(inside, (0, -1, 1.8))
    spot((-3, -3, 4), (0, 0, 1.8), 600, (0.85, 0.9, 1), 30, 0.4, 0.1)
    rim = light("AREA", (4, -1, 3), 300, (1, 0.1, 0.07), 3); aim(rim, (0, 0, 1.8))
    cam([(1, (-1.8, -5.5, 1.6)), (n, (-0.6, -4.2, 1.8))], (0, 0, 1.8), 35, 3)


def boardroom(n):
    haze(0.03, (0.8, 0.85, 1))
    floor((0.03, 0.03, 0.032, 1), 0.25)
    w = wood(base=(0.08, 0.035, 0.015, 1))
    t = add("cube", (0, 0, 0.75), (1.0, 4.0, 0.05), m=w); bevel(t, 0.02)
    add("cube", (0, 0, 0.38), (0.6, 3.6, 0.36), m=mat("base", (0.02, 0.02, 0.02, 1)))
    leather = mat("leather", (0.04, 0.03, 0.03, 1), rough=0.45)
    for s in (-1, 1):
        for y in [-3 + k * 1.2 for k in range(6)]:
            add("cube", (s * 1.4, y, 0.5), (0.3, 0.3, 0.06), m=leather); add("cube", (s * 1.68, y, 0.95), (0.04, 0.28, 0.45), m=leather)
    for y in (-2, 0, 2):
        add("cube", (0.35, y, 0.81), (0.15, 0.2, 0.003), m=noise_mat("paper", (0.85, 0.83, 0.78, 1), 90))
    add("cube", (0, 4.6, 2), (4, 0.1, 2), m=mat("glass", (0.6, 0.7, 0.85, 1), emit=(0.55, 0.65, 0.85, 1), strength=2.5))
    for x in [-3.6 + k * 0.6 for k in range(13)]:
        add("cube", (x, 4.5, 2), (0.03, 0.05, 2), m=mat("mull", (0.01, 0.01, 0.01, 1)))
    sun = light("AREA", (0, 5.5, 2.5), 1500, (0.7, 0.8, 1), 6); aim(sun, (0, 0, 0.5))
    rim = light("AREA", (-3, -3, 2), 200, (1, 0.1, 0.07), 3); aim(rim, (0, 0, 0.8))
    cam([(1, (0.0, -5.5, 1.25)), (n, (0.0, -3.8, 1.15))], (0, 1.5, 0.85), 35, 2.8)


def shutter(n):
    haze(0.04, (0.7, 0.75, 0.9))
    floor((0.03, 0.03, 0.035, 1), 0.06)
    dark = mat("wall", (0.08, 0.07, 0.07, 1), rough=0.8)
    add("cube", (0, 1.2, 2.5), (5, 0.2, 2.5), m=dark)
    steel = mat("shutter", (0.35, 0.36, 0.38, 1), metal=0.7, rough=0.45)
    slats = []
    for k in range(26):
        s = add("cube", (0, 0.95, 0.1 + k * 0.12), (1.8, 0.03, 0.055), m=steel); slats.append(s)
    bpy.ops.object.empty_add(location=(0, 0.95, 0)); rig = bpy.context.active_object
    for s in slats:
        s.parent = rig; s.matrix_parent_inverse = rig.matrix_world.inverted()
    for f, z in [(1, 1.6), (int(n * 0.7), 0.0), (n, 0.0)]:
        rig.location.z = z; rig.keyframe_insert("location", frame=f)
    add("cube", (0, 1.02, 3.6), (1.6, 0.02, 0.22), m=mat("sign", (0.6, 0.04, 0.04, 1), emit=(1, 0.1, 0.08, 1), strength=2))
    inside = light("AREA", (0, 2.2, 1.5), 400, (1, 0.8, 0.5), 3); aim(inside, (0, 0, 1))
    add("cylinder", (-3.2, -1, 2), (0.05, 0.05, 2), m=dark)
    add("uv_sphere", (-3.2, -1, 4.1), (0.15, 0.15, 0.1), m=mat("bulb", (1, 1, 1, 1), emit=(1, 0.75, 0.45, 1), strength=30))
    light("POINT", (-3.2, -1, 4.0), 500, (1, 0.72, 0.42)).data.shadow_soft_size = 0.1
    rim = light("AREA", (4, -2, 3), 300, (1, 0.1, 0.07), 3); aim(rim, (0, 1, 1.5))
    cam([(1, (1.5, -6, 1.2)), (n, (0.8, -4.5, 1.5))], (0, 1, 1.6), 35, 3)


# ------------------------------------------------------------------ story shots (text and figures from the script)
def card(name, lines, w=900, h=420, tone=(232, 225, 208), ink=(25, 22, 20), accent=None, sizes=None, glow=0.0):
    """A flat printed card (plaque, label, index card) carrying real text from the script."""
    sizes = sizes or [int(h * 0.3)] + [int(h * 0.14)] * (len(lines) - 1)
    def draw(im, d):
        paper_bg(im, d, tone)
        y = int(h * 0.12)
        for k, (t, sz) in enumerate(zip(lines, sizes)):
            f = fnt(sz, mono=k > 0)
            d.text((int(w * 0.07), y), t, font=f, fill=accent if (accent and k == 0) else ink)
            y += int(sz * 1.25)
    m = tex_mat(name, img(name, w, h, draw), 0.7)
    if glow:
        nt = m.node_tree; b = nt.nodes["Principled BSDF"]
        nt.links.new(nt.nodes["Image Texture"].outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    return m


def plane_card(m, loc, size, rot=(math.pi / 2, 0, 0)):
    o = add("plane", loc, (size[0] / 2, size[1] / 2, 1), rot, m=m); return o


def timeline_rail(n):
    """1911 to 2022 as a rail of lit plaques the camera tracks along."""
    haze(0.02, (0.8, 0.82, 0.9))
    floor((0.015, 0.015, 0.018, 1), 0.15)
    brass = mat("brass", (0.6, 0.45, 0.2, 1), metal=1, rough=0.3)
    add("cube", (4.5, 0, 0.05), (6.5, 0.04, 0.04), m=brass)
    beats = [("1911", "Founded in Bombay"), ("1969", "Nationalised"), ("2017", "RBI restrictions (PCA)"),
             ("2019", "Rs 6,430 cr loss"), ("2022", "PCA lifted")]
    for k, (yr, cap) in enumerate(beats):
        x = k * 2.2
        add("cylinder", (x, 0, 0.45), (0.03, 0.03, 0.45), m=brass)
        red = k in (2, 3)
        cm = card(f"tl{k}", [yr, cap], 900, 420, accent=(150, 20, 18) if red else None)
        pl = plane_card(cm, (x, -0.02, 1.25), (1.6, 0.75)); bevel(pl, 0.0)
        st = 1 + int(k * n * 0.17)
        pl.scale = (0.8, 0.001, 0.375); pl.keyframe_insert("scale", frame=st)
        pl.scale = (0.8, 0.375, 0.375); pl.keyframe_insert("scale", frame=st + 18)
        l = spot((x, -2.5, 3.5), (x, 0, 1.2), 0, (1, 0.88, 0.7), 28, 0.5, 0.2)
        l.data.energy = 0; l.data.keyframe_insert("energy", frame=st)
        l.data.energy = 450; l.data.keyframe_insert("energy", frame=st + 12)
    rim = light("AREA", (10, 3, 2), 300, (1, 0.1, 0.07), 4); aim(rim, (4, 0, 1))
    cam([(1, (-1.5, -4.2, 1.5)), (n, (9.3, -4.2, 1.6))], (4.4, 0, 1.2), 32, 4)
    bpy.context.scene.camera.constraints[0].target.location.x = 0
    t = bpy.context.scene.camera.constraints[0].target
    for f, x in [(1, 0.0), (n, 8.8)]:
        t.location = (x, 0, 1.2); t.keyframe_insert("location", frame=f)


def divergence(n):
    """The RBI review: the reported loss bar grows, then the corrected bar rises past it."""
    haze(0.015, (0.8, 0.8, 0.9))
    floor((0.012, 0.012, 0.014, 1), 0.2)
    grey = mat("bar", (0.55, 0.55, 0.57, 1), rough=0.35)
    red = mat("red", (0.6, 0.03, 0.03, 1), rough=0.3, emit=(1, 0.05, 0.03, 1), strength=0.5)
    for k, (v, m_, lab, st) in enumerate([(5.641, grey, ["Rs 5,641 cr", "FY19 loss as reported"], 1),
                                          (6.430, red, ["Rs 6,430 cr", "after RBI's review"], int(n * 0.3))]):
        x = -1.1 + k * 2.2; h = v * 0.55
        b = add("cube", (x, 0, 0), (0.55, 0.55, 1), m=m_); bevel(b, 0.02)
        en = st + int(n * 0.22)
        b.scale.z = 0.001; b.location.z = 0; b.keyframe_insert("scale", frame=st); b.keyframe_insert("location", frame=st)
        b.scale.z = h / 2; b.location.z = h / 2; b.keyframe_insert("scale", frame=en); b.keyframe_insert("location", frame=en)
        pl = plane_card(card(f"dv{k}", lab, 900, 300, accent=(150, 20, 18) if k else None), (x, -0.6, h + 0.55), (1.5, 0.5))
        pl.scale = (0.75, 0.001, 0.25); pl.keyframe_insert("scale", frame=en)
        pl.scale = (0.75, 0.25, 0.25); pl.keyframe_insert("scale", frame=en + 12)
    spot((-3, -4, 6), (0, 0, 1.5), 1300, (1, 0.92, 0.82), 40, 0.5, 0.3)
    rim = light("AREA", (4, 3, 2), 500, (1, 0.1, 0.07), 4); aim(rim, (0, 0, 1.5))
    cam([(1, (-3.6, -10.5, 2.6)), (n, (-1.0, -9.2, 3.0))], (0, 0, 2.0), 38, 5)


HEADLINES = [("BUSINESS STANDARD", "Central Bank of India reports higher Rs 6,430-cr loss for FY19"),
             ("BUSINESS STANDARD", "RBI takes Central Bank of India out of PCA framework"),
             ("BUSINESS STANDARD", "CBI books textile major S Kumars in Rs 1,245 crore loan fraud case"),
             ("FREE PRESS JOURNAL", "CBI finds no bank officials' role in Rs 5,758 crore HDIL loan fraud case"),
             ("ETV BHARAT", "SC rejects CBI plea challenging discharge of ex-CMD in loan fraud case")]


def newspaper_tex(k, outlet, head):
    def draw(im, d):
        paper_bg(im, d, (222, 216, 200))
        d.text((40, 24), outlet, font=fnt(54), fill=(20, 20, 20))
        d.line((40, 96, im.size[0] - 40, 96), fill=(30, 30, 30), width=3)
        words, line, y = head.split(), "", 120
        for w in words:
            if len(line + " " + w) > 26:
                d.text((40, y), line.strip(), font=fnt(62), fill=(15, 15, 15)); y += 76; line = ""
            line += " " + w
        d.text((40, y), line.strip(), font=fnt(62), fill=(15, 15, 15)); y += 110
        rnd = random.Random(k)
        for c in range(2):
            for r in range(14):
                x0 = 40 + c * (im.size[0] - 80) // 2
                d.line((x0, y + r * 26, x0 + (im.size[0] - 120) // 2 - rnd.randint(0, 80), y + r * 26), fill=(120, 118, 112), width=7)
    return img(f"np{k}", 1000, 1300, draw)


def newspapers(n):
    """Real headlines about the bank drop one by one onto a desk under a single lamp."""
    haze(0.02, (0.85, 0.85, 0.9))
    floor((0.02, 0.02, 0.022, 1), 0.5)
    add("cube", (0, 0, 0.7), (2.6, 1.6, 0.05), m=wood())
    order = HEADLINES if VAR == 0 else HEADLINES[::-1]
    for k, (outlet, head) in enumerate(order):
        m = tex_mat(f"np{k}", newspaper_tex(k + 10 * VAR, outlet, head), 0.75)
        pg = add("plane", (0, 0, 0), (0.5, 0.65, 1), m=m)
        rz = math.radians(random.Random(k).uniform(-14, 14)); ox = (k - 2) * 0.28; oy = random.Random(k + 9).uniform(-0.2, 0.2)
        st = 1 + int(k * n * 0.16)
        pg.location = (ox, oy, 2.6); pg.rotation_euler = (0.5, 0.3, rz + 0.6)
        pg.keyframe_insert("location", frame=st); pg.keyframe_insert("rotation_euler", frame=st)
        pg.location = (ox, oy, 0.752 + k * 0.002); pg.rotation_euler = (0, 0, rz)
        pg.keyframe_insert("location", frame=st + 14); pg.keyframe_insert("rotation_euler", frame=st + 14)
    if not prop("lamp", (1.75, 0.95, 0.75), 0.75, math.radians(200)):
        add("uv_sphere", (1.9, 1.0, 2.0), (0.12, 0.12, 0.08), m=mat("bulb", (1, 1, 1, 1), emit=(1, 0.8, 0.5, 1), strength=30))
    prop("books", (-1.9, 1.0, 0.75), 0.32, math.radians(15)); prop("glass", (1.2, -0.7, 0.75), 0.05, math.radians(40))
    spot((1.9, 1.0, 2.0), (0, 0, 0.75), 450, (1, 0.82, 0.55), 55, 0.6, 0.15)
    rim = light("AREA", (-3, 2, 2), 300, (1, 0.1, 0.07), 3); aim(rim, (0, 0, 0.8))
    cam([(1, (0.2, -2.6, 3.2)), (n, (0.0, -1.7, 2.6))], (0, 0.05, 0.75), 35, 3.5)


def pca_cage(n):
    """The bank, in miniature, as RBI's restrictions close around it."""
    haze(0.025, (0.8, 0.85, 1))
    floor((0.03, 0.03, 0.032, 1), 0.3)
    mb = marble()
    add("cube", (0, 0, 0.12), (1.3, 0.9, 0.12), m=mb)
    add("cube", (0, 0.1, 0.9), (1.05, 0.65, 0.66), m=mb)
    add("cube", (0, -0.45, 1.66), (1.15, 0.12, 0.1), m=mb)
    for x in [-0.8 + k * 0.4 for k in range(5)]:
        c = add("cylinder", (x, -0.62, 0.9), (0.07, 0.07, 0.66), m=mb); bpy.ops.object.shade_smooth()
    plane_card(card("cbname", ["CENTRAL BANK OF INDIA"], 1200, 140, (205, 198, 182), sizes=[64]), (0, -0.585, 1.66), (1.9, 0.22))
    steel = mat("bars", (0.3, 0.31, 0.33, 1), metal=1, rough=0.35)
    bpy.ops.object.empty_add(location=(0, 0, 0)); rig = bpy.context.active_object
    for k in range(28):
        a = k * 2 * math.pi / 28
        b = add("cylinder", (math.cos(a) * 1.9, math.sin(a) * 1.5, 1.3), (0.025, 0.025, 1.3), m=steel)
        b.parent = rig
    for z in (0.05, 2.55):
        r = add("torus", (0, 0, z), (1.9, 1.5, 1), m=steel, major_radius=1, minor_radius=0.03); r.parent = rig
    for f, z in [(1, 3.4), (int(n * 0.55), 0.0), (n, 0.0)]:
        rig.location.z = z; rig.keyframe_insert("location", frame=f)
    pl = plane_card(card("pca", ["PCA", "June 2017 - Sept 2022"], 900, 320, accent=(150, 20, 18), glow=0.15), (0, -2.1, 0.5), (1.4, 0.5),
                    (math.radians(70), 0, 0))
    spot((-2, -4, 5), (0, 0, 1), 900, (0.9, 0.92, 1), 35, 0.5, 0.2)
    rim = light("AREA", (3, 3, 3), 400, (1, 0.1, 0.07), 3); aim(rim, (0, 0, 1))
    cam([(1, (-3.0, -8.5, 3.6)), (n, (-1.4, -7.0, 2.6))], (0, 0, 1.1), 38, 5)


def file_stack(n):
    """The film's signature: one tower of red-tied recovery files on a ledger desk in an empty hall. The camera
    starts at desk level on the top file sliding into place, then pulls back until the tower stands alone."""
    haze(0.03, (0.8, 0.8, 0.85))
    floor((0.018, 0.018, 0.02, 1), 0.5)
    desk = add("cube", (0, 0, 0.38), (1.1, 0.7, 0.04), m=wood())
    tones = [(0.58, 0.47, 0.31, 1), (0.62, 0.53, 0.37, 1), (0.5, 0.41, 0.28, 1)]
    mats = [noise_mat(f"fs{k}", c, 30, 0.9) for k, c in enumerate(tones)]
    red = mat("tie", (0.55, 0.03, 0.03, 1), rough=0.55)
    rnd = random.Random(11); z = 0.44
    for k in range(64):
        f = add("cube", (rnd.uniform(-.02, .02), rnd.uniform(-.015, .015), z), (0.34, 0.24, 0.02),
                (0, 0, rnd.uniform(-.05, .05)), m=mats[rnd.randrange(3)])
        add("cube", (f.location.x, f.location.y, z), (0.012, 0.245, 0.022), m=red)
        z += 0.042
    top = add("cube", (0.9, 0.0, z), (0.34, 0.24, 0.02), (0, 0, 0.3), m=mats[0])
    top.keyframe_insert("location", frame=1); top.keyframe_insert("rotation_euler", frame=1)
    top.location = (0, 0, z); top.rotation_euler = (0, 0, 0.02)
    top.keyframe_insert("location", frame=40); top.keyframe_insert("rotation_euler", frame=40)
    key = spot((-1.6, -1.4, 4.2), (0, 0, z * 0.6), 700, (1, 0.86, 0.66), 28, 0.5, 0.05)
    rim = light("AREA", (1.4, 2.2, 2.5), 500, (1, 0.12, 0.08), 3); aim(rim, (0, 0, z * 0.7))
    prac = light("POINT", (-3, 4, 1.8), 40, (0.6, 0.75, 1.0)); 
    cam([(1, (0.0, -1.0, z + 0.05)), (n * 0.45, (0.4, -2.6, z * 0.8)), (n, (1.2, -7.5, z * 0.7))], (0, 0, z * 0.62), 35, 2.8)


def evidence_board(n):
    """Cork board of the cases, joined by red string, the camera pushing in."""
    haze(0.02, (0.85, 0.85, 0.9))
    floor((0.02, 0.02, 0.022, 1), 0.5)
    cork = noise_mat("cork", (0.42, 0.28, 0.15, 1), 160)
    add("cube", (0, 0.5, 2), (2.6, 0.04, 1.5), m=cork)
    cases = [((-1.7, 2.9), ["CHENNAI 1996", "2 managers jailed"]), ((0.0, 3.0), ["ELECTROTHERM", "ex-chairman discharged"]),
             ((1.7, 2.8), ["S KUMARS", "Rs 1,245 cr (alleged)"]), ((-1.6, 1.2), ["HDIL", "no officials' role: CBI"]),
             ((0.1, 1.1), ["GITANJALI GEMS", "Rs 2,815 cr"]), ((1.7, 1.3), ["RELIANCE TELECOM", "classed fraud, 2025"])]
    red = mat("string", (0.7, 0.03, 0.03, 1), rough=0.6, emit=(0.8, 0.02, 0.02, 1), strength=0.3)
    pins = []
    for k, ((x, z), lab) in enumerate(cases):
        pl = plane_card(card(f"ev{k}", lab, 800, 380, (238, 234, 222), accent=(150, 20, 18), sizes=[70, 44]), (x, 0.455, z), (1.15, 0.55),
                        (math.pi / 2, random.Random(k).uniform(-0.06, 0.06), 0))
        pin = (x, 0.43, z + 0.22); pins.append(pin)
        add("uv_sphere", pin, (0.04, 0.04, 0.04), m=red)
    centre = (0.0, 0.43, 2.05)
    plane_card(card("cbi", ["CENTRAL BANK", "OF INDIA"], 700, 300, (20, 20, 22), (230, 225, 210), sizes=[80, 80]), (0, 0.45, 2.05), (0.9, 0.38))
    for k, p in enumerate(pins):
        v = Vector(p) - Vector(centre); mid = (Vector(p) + Vector(centre)) / 2
        s = add("cylinder", tuple(mid), (0.006, 0.006, v.length / 2), m=red)
        s.rotation_mode = "QUATERNION"; s.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(v.normalized())
        st = 10 + k * int(n * 0.1)
        s.scale = (0.006, 0.006, 0.001); s.keyframe_insert("scale", frame=st)
        s.scale = (0.006, 0.006, v.length / 2); s.keyframe_insert("scale", frame=st + 15)
    spot((0, -3.5, 4.5), (0, 0.5, 2), 1100, (1, 0.85, 0.6), 45, 0.6, 0.2)
    rim = light("AREA", (-3, -1, 2), 300, (1, 0.1, 0.07), 3); aim(rim, (0, 0.5, 2))
    cam([(1, (0.4, -6.5, 2.1)), (n, (0.0, -4.2, 2.05))], (0, 0.45, 2.05), 40, 5)


def photo_shot(n):
    """A real archive photo (Wikimedia Commons, free licence) placed in the 3D world as a physical print.
    PHOTO = image path; STYLE = frame (portrait on a wall), desk (print under a lamp) or board (pinned evidence)."""
    path, style = os.environ["PHOTO"], os.environ.get("STYLE", "desk")
    im = Image.open(path).convert("RGB"); w, h = im.size; k = 1.6 / max(w, h); pw, ph = w * k, h * k
    m = tex_mat("photo", path, 0.45)
    if style == "frame":
        haze(0.02, (0.85, 0.85, 0.9)); floor((0.02, 0.02, 0.022, 1), 0.5)
        add("cube", (0, 0.3, 2.2), (4, 0.1, 2.2), m=noise_mat("wall", (0.07, 0.065, 0.06, 1), 30, 0.9))
        fr = add("cube", (0, 0.17, 1.9), (pw / 2 + 0.12, 0.04, ph / 2 + 0.12), m=wood(base=(0.05, 0.025, 0.012, 1))); bevel(fr, 0.02)
        add("cube", (0, 0.13, 1.9), (pw / 2 + 0.04, 0.01, ph / 2 + 0.04), m=mat("mat", (0.8, 0.78, 0.72, 1)))
        plane_card(m, (0, 0.11, 1.9), (pw, ph))
        spot((0, -1.8, 4.2), (0, 0.1, 1.9), 700, (1, 0.86, 0.66), 32, 0.5, 0.1)
        rim = light("AREA", (-3, -1, 2), 150, (1, 0.1, 0.07), 3); aim(rim, (0, 0, 1.9))
        cam([(1, (0.6, -5.6, 1.85)), (n, (0.1, -4.1, 1.9))], (0, 0.1, 1.9), 45, 4)
    elif style == "board":
        haze(0.02, (0.85, 0.85, 0.9)); floor((0.02, 0.02, 0.022, 1), 0.5)
        add("cube", (0, 0.5, 2), (2.6, 0.04, 1.5), m=noise_mat("cork", (0.42, 0.28, 0.15, 1), 160))
        pl = plane_card(m, (0, 0.455, 2.0), (pw, ph), (math.pi / 2, 0.03, 0))
        tape = mat("tape", (0.85, 0.82, 0.7, 1), rough=0.8)
        for sx in (-1, 1):
            add("cube", (sx * pw / 2, 0.45, 2.0 + ph / 2), (0.16, 0.003, 0.05), (0, sx * 0.6, 0), m=tape)
        add("uv_sphere", (0.9, 0.43, 2.9), (0.04, 0.04, 0.04), m=mat("pin", (0.7, 0.03, 0.03, 1)))
        spot((0.5, -3.5, 4.5), (0, 0.5, 2), 1000, (1, 0.85, 0.6), 40, 0.6, 0.2)
        cam([(1, (-0.8, -5.0, 2.3)), (n, (-0.1, -3.6, 2.05))], (0, 0.45, 2.0), 40, 4)
    else:
        haze(0.02, (0.85, 0.85, 0.9)); floor((0.02, 0.02, 0.022, 1), 0.5)
        add("cube", (0, 0, 0.7), (2.6, 1.6, 0.05), m=wood())
        for k_ in range(3):
            add("plane", (-1.0 + k_ * 1.1, 0.5 - k_ * 0.3, 0.751), (0.5, 0.65, 1), (0, 0, 0.3 * k_ - 0.3), m=tex_mat(
                f"bg{k_}", letter_tex(), 0.8))
        pr = add("plane", (0.1, -0.05, 0.756), (pw / 2, ph / 2, 1), (0, 0, -0.06), m=m)
        add("cube", (0.1, -0.05, 0.754), (pw / 2 + 0.05, ph / 2 + 0.05, 0.001), (0, 0, -0.06), m=mat("border", (0.9, 0.88, 0.83, 1)))
        if not prop("glass", (1.3, -0.6, 0.75), 0.05, math.radians(-30)):
            add("cylinder", (1.6, 0.9, 0.82), (0.25, 0.25, 0.05), m=mat("glassw", (0.8, 0.85, 0.9, 1), rough=0.05))
        prop("lamp", (1.9, 1.1, 0.75), 0.75, math.radians(210)); prop("books", (-2.0, 1.1, 0.75), 0.3, math.radians(-10))
        spot((1.8, 1.0, 2.1), (0.1, 0, 0.75), 600, (1, 0.82, 0.55), 55, 0.6, 0.15)
        cam([(1, (0.9, -2.2, 2.6)), (n, (0.2, -1.4, 2.4))], (0.1, -0.05, 0.75), 38, 3.5)


SHOTS = {f.__name__: f for f in (file_stack, letter_desk, notes_stack, ledger_red, bank_facade, counter_grille, loan_files,
                                 passport, stamp, courtroom, globe, chart_crash, vault_door, boardroom, shutter,
                                 timeline_rail, divergence, newspapers, pca_cage, evidence_board, photo_shot)}


def main(argv):
    global VAR
    shot, out = argv[0], argv[1]
    n = int(argv[2]) if len(argv) > 2 else 250
    samples = int(argv[3]) if len(argv) > 3 else 32
    VAR = int(argv[4]) if len(argv) > 4 else 0
    still = len(argv) > 5 and argv[5] == "still"
    sc = reset(n)
    sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.cycles.volume_step_rate = 4; sc.cycles.max_bounces = 6
    if os.environ.get("CYCLES_GPU"):                 # Kaggle / local NVIDIA card
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = kind; prefs.get_devices()
                for d in prefs.devices: d.use = d.type != "CPU"
                sc.cycles.device = "GPU"
                sc.cycles.denoiser = "OPENIMAGEDENOISE"   # OptiX denoiser fails on Kaggle drivers; OIDN works on every machine
                print("GPU:", kind, [d.name for d in prefs.devices if d.use]); break
            except Exception as e:
                print("no", kind, e)
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = float(os.environ.get("NOISE", "0.02"))
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5       # 180-degree shutter, like a film camera
    try:
        sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    SHOTS[shot](n)
    for o in bpy.data.objects:            # keep the red rim a thin accent, never a red wash
        if o.type == "LIGHT" and o.data.color[0] > 0.9 and o.data.color[1] < 0.2:
            o.data.energy *= 0.18
    sc.render.image_settings.file_format = "PNG"
    if still:
        sc.render.resolution_x, sc.render.resolution_y = (1920, 1080) if os.environ.get("BIG") else (960, 540)
        sc.frame_set(int(n * 0.6)); sc.render.filepath = f"{out}/{shot}_{VAR}.png"
        bpy.ops.render.render(write_still=True); return
    sc.frame_step = int(os.environ.get("FRAME_STEP", "2"))
    sc.render.filepath = f"{out}/{shot}_{VAR}_"
    sc.render.use_overwrite = not os.environ.get("RESUME")   # PNG frames: a crashed run picks up where it stopped
    if os.environ.get("DIRECT_MP4"):                 # no ffmpeg needed: Blender writes the finished 1080p25 H.264 clip
        sc.frame_step = 1; sc.render.fps = 25; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
        sc.render.image_settings.file_format = "FFMPEG"
        sc.render.ffmpeg.format = "MPEG4"; sc.render.ffmpeg.codec = "H264"
        sc.render.ffmpeg.constant_rate_factor = "PERC_LOSSLESS"; sc.render.ffmpeg.ffmpeg_preset = "BEST"
        sc.render.filepath = f"{out}/hero_{shot}_{VAR}.mp4"
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
