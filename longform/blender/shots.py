"""Procedural 3D B-roll shots, modelled and animated in Blender by code (no AI, no stock).

    blender -b -P longform/blender/shots.py -- <shot> <out_dir> [frames] [samples]
    python  longform/blender/shots.py <shot> <out_dir>        (with the `bpy` module)

Shots: coins, notes, bank, vault, bars, notes_fall, archive, gavel, lock, skyline, scales.
Look: dark studio, deep red key light, warm practicals, shallow depth of field. Rendered with Cycles on CPU.
"""
import math
import random
import sys

import bpy
from mathutils import Vector

RED = (0.62, 0.05, 0.06, 1)
PAPER = (0.86, 0.83, 0.76, 1)
INK = (0.02, 0.02, 0.022, 1)


def reset(frames):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, frames
    sc.render.fps = 25
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.render.resolution_x, sc.render.resolution_y = 1280, 720
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.006, 0.006, 0.008, 1); bg.inputs[1].default_value = 1
    return sc


def mat(name, color, metal=0.0, rough=0.5, emit=None, strength=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = emit
        b.inputs["Emission Strength"].default_value = strength
    return m


def noise_mat(name, color, scale=40, rough=0.6):
    """Paper/stone with a little texture so surfaces don't look like plastic."""
    m = mat(name, color, rough=rough)
    nt = m.node_tree
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    mix = nt.nodes.new("ShaderNodeMixRGB"); mix.blend_type = "MULTIPLY"; mix.inputs[0].default_value = 0.18
    mix.inputs[1].default_value = color
    nt.links.new(n.outputs["Color"], mix.inputs[2])
    nt.links.new(mix.outputs[0], nt.nodes["Principled BSDF"].inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
    nt.links.new(n.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return m


def add(prim, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), m=None, **kw):
    getattr(bpy.ops.mesh, f"primitive_{prim}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object; o.scale = scale
    if m:
        o.data.materials.append(m)
    return o


def bevel(o, w=0.02, seg=3):
    md = o.modifiers.new("b", "BEVEL"); md.width = w; md.segments = seg
    return o


def light(kind, loc, energy, color=(1, 1, 1), size=1.0, rot=(0, 0, 0)):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=rot)
    l = bpy.context.active_object
    l.data.energy = energy; l.data.color = color
    if hasattr(l.data, "size"):
        l.data.size = size
    if kind == "AREA":
        l.data.size = size
    return l


def aim(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def camera(path, target, lens=50, fstop=2.8, focus=None):
    """path: list of (frame, location). Camera always looks at target; depth of field on the target."""
    bpy.ops.object.camera_add(location=path[0][1])
    cam = bpy.context.active_object; bpy.context.scene.camera = cam
    cam.data.lens = lens
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = focus or (Vector(target) - Vector(path[0][1])).length
    for f, loc in path:
        cam.location = loc; aim(cam, target)
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    return cam


def studio(key=(4, -4, 5), rim=(-5, 4, 4), red=True):
    k = light("AREA", key, 700, (1, 0.86, 0.72), size=3); aim(k, (0, 0, 0.5))
    r = light("AREA", rim, 900 if red else 400, (1, 0.1, 0.08) if red else (0.6, 0.7, 1), size=4); aim(r, (0, 0, 0.5))
    f = light("AREA", (0, -6, 1), 120, (0.7, 0.8, 1), size=6); aim(f, (0, 0, 0.5))
    floor = add("plane", (0, 0, 0), (40, 40, 1), m=mat("floor", (0.03, 0.03, 0.035, 1), rough=0.35))
    return floor


# ------------------------------------------------------------------ shots
def coins(n):
    studio()
    gold = mat("gold", (0.85, 0.62, 0.3, 1), metal=1, rough=0.28)
    rnd = random.Random(2)
    for gx in range(-3, 4):
        for gy in range(-2, 4):
            h = rnd.randint(3, 16)
            for k in range(h):
                c = add("cylinder", (gx * 0.75 + rnd.uniform(-.03, .03), gy * 0.75 + rnd.uniform(-.03, .03), 0.045 + k * 0.085),
                        (0.3, 0.3, 0.04), m=gold, vertices=32)
                c.rotation_euler[2] = rnd.uniform(0, 3)
                bevel(c, 0.01, 2)
    camera([(1, (-3.4, -5.5, 1.1)), (n, (1.6, -5.0, 1.6))], (0, 0, 0.7), lens=60, fstop=2.0)


def notes(n):
    studio()
    rnd = random.Random(3)
    cols = [(0.55, 0.6, 0.5, 1), (0.7, 0.55, 0.6, 1), (0.62, 0.6, 0.68, 1)]
    band = mat("band", RED, rough=0.4)
    for gx in range(-2, 3):
        for gy in range(-1, 3):
            m = noise_mat(f"n{gx}{gy}", cols[(gx + gy) % 3], 120)
            for k in range(rnd.randint(2, 6)):
                z = 0.12 + k * 0.24
                b = add("cube", (gx * 1.9, gy * 1.0, z), (0.8, 0.38, 0.11), m=m); bevel(b, 0.01)
                b.rotation_euler[2] = rnd.uniform(-0.05, 0.05)
                add("cube", (gx * 1.9, gy * 1.0, z), (0.09, 0.385, 0.112), m=band)
    camera([(1, (5, -4.5, 3.2)), (n, (-1, -6.2, 2.0))], (0, 0.5, 0.6), lens=45, fstop=2.2)


def bank(n):
    stone = noise_mat("stone", (0.62, 0.6, 0.56, 1), 18, 0.75)
    for k in range(5):     # steps
        add("cube", (0, -2.2 - k * 0.35, 0.1 + (4 - k) * 0.2), (7.5 + k * 0.3, 0.35, 0.1 + (4 - k) * 0.2), m=stone)
    add("cube", (0, 0, 1.0), (7, 2, 0.15), m=stone)
    for x in [-5.6 + i * 1.6 for i in range(8)]:
        c = add("cylinder", (x, -1.6, 3.4), (0.36, 0.36, 2.3), m=stone, vertices=24)
        add("cube", (x, -1.6, 5.8), (0.55, 0.55, 0.12), m=stone)
        add("cube", (x, -1.6, 1.15), (0.5, 0.5, 0.1), m=stone)
    add("cube", (0, -1.2, 6.3), (7.1, 0.9, 0.4), m=stone)
    add("cube", (0, -1.2, 6.95), (6.6, 0.8, 0.25), m=stone)
    add("cube", (0, -1.2, 7.35), (5.8, 0.7, 0.15), m=stone)
    add("cube", (0, 0.4, 3.6), (6.8, 0.3, 2.6), m=noise_mat("wall", (0.35, 0.33, 0.3, 1), 10))
    for x in (-3.2, 0, 3.2):   # lit doorways
        add("cube", (x, 0.08, 2.4), (0.55, 0.05, 1.2), m=mat("door", (0, 0, 0, 1), emit=(1, 0.6, 0.3, 1), strength=6))
    add("plane", (0, -12, 0), (60, 60, 1), m=mat("street", (0.02, 0.02, 0.025, 1), rough=0.15))
    s = light("SUN", (0, 0, 10), 1.2, (0.55, 0.65, 1), rot=(1.1, 0, 0.5))
    k = light("AREA", (-6, -9, 3), 1500, (1, 0.25, 0.15), size=5); aim(k, (0, 0, 4))
    w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (0.02, 0.025, 0.045, 1)
    camera([(1, (2.5, -19, 1.6)), (n, (0.5, -13.5, 2.0))], (0, 0, 4.2), lens=35, fstop=5.6)


def vault(n):
    steel = mat("steel", (0.55, 0.56, 0.6, 1), metal=1, rough=0.3)
    dark = mat("dk", (0.08, 0.08, 0.09, 1), metal=1, rough=0.5)
    add("cube", (0, 0.5, 2.5), (6, 0.5, 4), m=noise_mat("wall", (0.18, 0.18, 0.19, 1), 6))
    ring = add("cylinder", (0, -0.05, 2.5), (2.3, 2.3, 0.15), (math.pi / 2, 0, 0), m=dark, vertices=96)
    bpy.ops.object.empty_add(location=(2.15, -0.4, 2.5)); hinge = bpy.context.active_object
    door = add("cylinder", (0, -0.4, 2.5), (2.1, 2.1, 0.35), (math.pi / 2, 0, 0), m=steel, vertices=96); bevel(door, 0.04)
    door.parent = hinge; door.matrix_parent_inverse = hinge.matrix_world.inverted()
    for a in range(12):
        ang = a / 12 * math.tau
        b = add("cylinder", (math.cos(ang) * 1.75, -0.78, 2.5 + math.sin(ang) * 1.75), (0.11, 0.11, 0.05), (math.pi / 2, 0, 0), m=dark)
        b.parent = hinge; b.matrix_parent_inverse = hinge.matrix_world.inverted()
    hub = add("cylinder", (0, -0.85, 2.5), (0.35, 0.35, 0.12), (math.pi / 2, 0, 0), m=dark)
    hub.parent = hinge; hub.matrix_parent_inverse = hinge.matrix_world.inverted()
    for a in range(3):
        sp = add("cylinder", (0, -0.95, 2.5), (0.05, 0.05, 0.9), (0, a * math.pi / 3, 0), m=steel)
        sp.rotation_euler = (math.pi / 2, 0, 0); sp.rotation_euler.rotate_axis("Y", a * math.pi / 3)
        sp.parent = hinge; sp.matrix_parent_inverse = hinge.matrix_world.inverted()
    light("POINT", (0, 3, 2.5), 3000, (1, 0.7, 0.35))      # gold glow behind the door
    k = light("AREA", (4, -5, 5), 600, (1, 0.9, 0.8), size=3); aim(k, (0, 0, 2.5))
    r = light("AREA", (-5, -3, 1), 500, (1, 0.12, 0.1), size=3); aim(r, (0, 0, 2.5))
    add("plane", (0, -5, 0), (30, 30, 1), m=mat("fl", (0.03, 0.03, 0.03, 1), rough=0.3))
    hinge.rotation_euler = (0, 0, 0); hinge.keyframe_insert("rotation_euler", frame=int(n * 0.25))
    hinge.rotation_euler = (0, 0, -1.2); hinge.keyframe_insert("rotation_euler", frame=n)
    camera([(1, (-2.5, -8.5, 2.2)), (n, (-1.2, -6.5, 2.4))], (0, 0, 2.5), lens=40, fstop=4)


def bars(n):
    studio()
    vals = [0.6, -1.4, -2.4, -5.1, -5.6, -1.1, -0.9, 1.0, 1.6, 2.5, 3.8, 4.4]
    for k, v in enumerate(vals):
        m = mat(f"b{k}", RED if v < 0 else PAPER, rough=0.35)
        b = add("cube", (k * 0.9 - 5, 0, 0), (0.32, 0.32, 0.01), m=m); bevel(b, 0.03)
        h = abs(v) * 0.35
        b.keyframe_insert("scale", frame=1 + k * 3); b.keyframe_insert("location", frame=1 + k * 3)
        b.scale[2] = h; b.location[2] = h if v > 0 else 0.02
        if v < 0:
            b.location[1] = 0; b.location[2] = h
        b.keyframe_insert("scale", frame=25 + k * 3); b.keyframe_insert("location", frame=25 + k * 3)
    camera([(1, (3, -9, 3.5)), (n, (-3, -8, 2.2))], (0, 0, 1), lens=40, fstop=4)


def notes_fall(n):
    studio(red=True)
    rnd = random.Random(5)
    ms = [noise_mat(f"m{k}", c, 150) for k, c in enumerate([(0.55, 0.6, 0.5, 1), (0.7, 0.55, 0.6, 1), (0.62, 0.6, 0.68, 1)])]
    for k in range(140):
        p = add("plane", (0, 0, 0), (0.33, 0.15, 1), m=ms[k % 3])
        x, y = rnd.uniform(-4, 4), rnd.uniform(-2, 4)
        z0 = rnd.uniform(4, 12); off = rnd.uniform(0, n)
        for f in (1, n):
            t = (f + off) / n
            p.location = (x + math.sin(t * 6 + k) * 0.4, y, z0 - t * 9)
            p.rotation_euler = (t * 7 + k, t * 5, t * 3 + k)
            p.keyframe_insert("location", frame=f); p.keyframe_insert("rotation_euler", frame=f)
    camera([(1, (0, -9, 2.5)), (n, (0.8, -8, 2.0))], (0, 0, 2.5), lens=45, fstop=2.8)


def archive(n):
    rnd = random.Random(7)
    shelf = mat("shelf", (0.12, 0.1, 0.09, 1), rough=0.6)
    boxes = [noise_mat(f"bx{k}", c, 25) for k, c in enumerate([(0.55, 0.45, 0.32, 1), (0.48, 0.4, 0.3, 1), (0.6, 0.52, 0.4, 1)])]
    for side in (-1.4, 1.4):
        for z in (0.4, 1.3, 2.2, 3.1):
            add("cube", (side, 10, z), (0.45, 12, 0.03), m=shelf)
            y = -1.5
            while y < 21:
                w = rnd.uniform(0.18, 0.32)
                b = add("cube", (side, y + w, z + 0.32), (0.4, w, 0.29), m=boxes[rnd.randint(0, 2)]); bevel(b, 0.01)
                y += 2 * w + 0.03
    for y in range(0, 22, 4):
        l = light("AREA", (0, y, 3.8), 120, (1, 0.8, 0.55), size=0.6); l.rotation_euler = (0, 0, 0)
    light("AREA", (0, 22, 2), 600, (1, 0.1, 0.08), size=2)
    add("plane", (0, 10, 0), (4, 14, 1), m=mat("fl", (0.04, 0.04, 0.04, 1), rough=0.3))
    camera([(1, (0, -2.5, 1.6)), (n, (0, 6, 1.6))], (0, 18, 1.6), lens=28, fstop=4)


def gavel(n):
    studio()
    wood = noise_mat("wood", (0.25, 0.12, 0.06, 1), 8, 0.4)
    add("cylinder", (0, 0, 0.12), (0.7, 0.7, 0.12), m=wood, vertices=64)
    bpy.ops.object.empty_add(location=(1.8, 0, 0.6)); piv = bpy.context.active_object
    head = add("cylinder", (0, 0, 0.62), (0.22, 0.22, 0.55), (math.pi / 2, 0, 0), m=wood, vertices=48); bevel(head, 0.04)
    handle = add("cylinder", (0.9, 0, 0.62), (0.06, 0.06, 0.9), (0, math.pi / 2, 0), m=wood)
    for o in (head, handle):
        o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted()
    keys = [(1, -0.9), (int(n * 0.45), -0.9), (int(n * 0.55), 0.06), (int(n * 0.6), -0.05), (int(n * 0.66), 0.0), (n, 0.0)]
    for f, a in keys:
        piv.rotation_euler = (0, a, 0); piv.keyframe_insert("rotation_euler", frame=f)
    camera([(1, (-1.5, -3.6, 1.2)), (n, (-0.8, -3.0, 0.9))], (0.4, 0, 0.45), lens=55, fstop=2.0)


def lock(n):
    studio()
    steel = mat("st", (0.5, 0.5, 0.52, 1), metal=1, rough=0.35)
    add("cube", (0, 0.4, 2), (3, 0.1, 2), m=noise_mat("door", (0.2, 0.2, 0.22, 1), 4))
    for x in (-1.2, 1.2):
        add("cylinder", (x, 0.25, 2), (0.06, 0.06, 1.8), m=steel)
    for k in range(-7, 8):
        t = add("torus", (k * 0.32, 0.15, 2 + math.sin(k / 2) * 0.05), (1, 1, 1),
                (math.pi / 2 if k % 2 else 0, 0, 0), m=steel, major_radius=0.17, minor_radius=0.045)
    body = add("cube", (0, 0.05, 1.55), (0.36, 0.14, 0.3), m=mat("brass", (0.75, 0.55, 0.25, 1), metal=1, rough=0.3)); bevel(body, 0.05)
    add("torus", (0, 0.05, 1.95), (1, 1, 1), (math.pi / 2, 0, 0), m=steel, major_radius=0.24, minor_radius=0.05)
    camera([(1, (1.4, -4.2, 2.0)), (n, (-1.0, -3.8, 1.7))], (0, 0, 1.8), lens=60, fstop=2.2)


def skyline(n):
    rnd = random.Random(9)
    body = mat("tw", (0.05, 0.05, 0.06, 1), rough=0.4)
    for k in range(70):
        x, y = rnd.uniform(-14, 14), rnd.uniform(0, 14)
        h = rnd.uniform(2, 11)
        add("cube", (x, y, h / 2), (rnd.uniform(0.5, 1.1), rnd.uniform(0.5, 1.1), h / 2), m=body)
        win = mat(f"w{k}", (0, 0, 0, 1), emit=(1, 0.75, 0.45, 1), strength=0)
        ws = add("cube", (x, y - 1.15, h / 2), (0.45, 0.01, h / 2 * 0.9), m=win)
        node = win.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
        node.default_value = 2.2; node.keyframe_insert("default_value", frame=1)
        off = rnd.randint(int(n * 0.2), n + 40)
        node.keyframe_insert("default_value", frame=min(off, n))
        if off < n:
            node.default_value = 0.0; node.keyframe_insert("default_value", frame=off + 2)
    add("plane", (0, 0, 0), (60, 60, 1), m=mat("g", (0.02, 0.02, 0.02, 1), rough=0.2))
    w = bpy.context.scene.world.node_tree.nodes["Background"]; w.inputs[0].default_value = (0.012, 0.014, 0.03, 1)
    light("SUN", (0, 0, 10), 0.4, (0.5, 0.6, 1), rot=(1.2, 0, 0.3))
    camera([(1, (-6, -20, 3)), (n, (4, -18, 5))], (0, 6, 4), lens=35, fstop=8)


def scales(n):
    studio()
    brass = mat("brass", (0.78, 0.58, 0.28, 1), metal=1, rough=0.25)
    add("cylinder", (0, 0, 0.08), (0.8, 0.8, 0.08), m=brass, vertices=64)
    add("cylinder", (0, 0, 1.5), (0.06, 0.06, 1.45), m=brass)
    bpy.ops.object.empty_add(location=(0, 0, 2.9)); beam_p = bpy.context.active_object
    beam = add("cylinder", (0, 0, 2.9), (0.04, 0.04, 1.6), (0, math.pi / 2, 0), m=brass)
    beam.parent = beam_p; beam.matrix_parent_inverse = beam_p.matrix_world.inverted()
    pans = []
    for s in (-1, 1):
        bpy.ops.object.empty_add(location=(1.55 * s, 0, 2.9)); hp = bpy.context.active_object
        hp.parent = beam_p; hp.matrix_parent_inverse = beam_p.matrix_world.inverted()
        pan = add("uv_sphere", (1.55 * s, 0, 1.9), (0.6, 0.6, 0.12), m=brass)
        rod = add("cylinder", (1.55 * s, 0, 2.4), (0.015, 0.015, 0.5), m=brass)
        for o in (pan, rod):
            o.parent = hp; o.matrix_parent_inverse = hp.matrix_world.inverted()
        pans.append(hp)
    for f, a in [(1, 0.0), (int(n * 0.3), 0.0), (int(n * 0.75), 0.28), (n, 0.25)]:
        beam_p.rotation_euler = (0, a, 0); beam_p.keyframe_insert("rotation_euler", frame=f)
        for hp in pans:
            hp.rotation_euler = (0, -a, 0); hp.keyframe_insert("rotation_euler", frame=f)
    camera([(1, (0.5, -6.5, 2.4)), (n, (-0.8, -5.6, 2.2))], (0, 0, 2.1), lens=45, fstop=2.8)


SHOTS = {f.__name__: f for f in (coins, notes, bank, vault, bars, notes_fall, archive, gavel, lock, skyline, scales)}


def main(argv):
    shot, out = argv[0], argv[1]
    n = int(argv[2]) if len(argv) > 2 else 250
    samples = int(argv[3]) if len(argv) > 3 else 16
    sc = reset(n)
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    SHOTS[shot](n)
    sc.frame_step = 2            # render every other frame; edit.py interpolates back to 25 fps
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = f"{out}/{shot}_"
    bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    main(args)
