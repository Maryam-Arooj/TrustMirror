import bpy, math, random, sys
from mathutils import Vector, Euler

TEX = "/home/claude/render/tex/"
OUT = "/home/claude/render/out/"

def reset(res=(640, 800), samples=64):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_denoising = True
    try: sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception: pass
    sc.cycles.max_bounces = 8; sc.cycles.transmission_bounces = 8; sc.cycles.glossy_bounces = 4
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try: sc.view_settings.look = "AgX - Punchy"
    except Exception: pass
    sc.render.threads_mode = "FIXED"; sc.render.threads = 2
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes["Background"]
    env = nt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(bpy.utils.system_resource('DATAFILES') + "/studiolights/world/interior.exr")
    nt.links.new(env.outputs["Color"], bg.inputs["Color"]); bg.inputs[1].default_value = 0.9
    lp = nt.nodes.new("ShaderNodeLightPath"); mix = nt.nodes.new("ShaderNodeMixShader")
    solid = nt.nodes.new("ShaderNodeBackground"); solid.inputs[0].default_value = (0.8, 0.78, 0.76, 1)
    out = nt.nodes["World Output"]
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0]); nt.links.new(bg.outputs[0], mix.inputs[1])
    nt.links.new(solid.outputs[0], mix.inputs[2]); nt.links.new(mix.outputs[0], out.inputs[0])
    sc["solid"] = solid.name
    return sc

def worldcol(h):
    bpy.context.scene.world.node_tree.nodes[bpy.context.scene["solid"]].inputs[0].default_value = (*hexc(h), 1)

def mat(name, color, metal=0.0, rough=0.5, trans=0.0, ior=1.45, coat=0.0, sheen=0.0, img=None, scale=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["IOR"].default_value = ior
    b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Sheen Weight"].default_value = sheen
    if sheen: b.inputs["Sheen Roughness"].default_value = 0.35
    if img:
        t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(TEX + img + ".png")
        tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale, scale, scale)
        nt.links.new(tc.outputs["UV"], mp.inputs["Vector"]); nt.links.new(mp.outputs["Vector"], t.inputs["Vector"])
        nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
        bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08
        noise = nt.nodes.new("ShaderNodeTexWave"); noise.inputs["Scale"].default_value = 400
        nt.links.new(noise.outputs["Fac"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)

GOLD = lambda: mat("gold", (1.0, 0.72, 0.33), metal=1, rough=0.16)
def gem(color): return mat("gem", color, trans=1, rough=0.0, ior=2.0)
def pearl(): return mat("pearl", (0.93, 0.89, 0.82), rough=0.22, coat=1.0, sheen=0.3)

def assign(o, m): o.data.materials.append(m); return o

def smooth(o):
    for p in o.data.polygons: p.use_smooth = True
    return o

def backdrop(color_hex, silk=True, img=None):
    bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0, 0))
    p = bpy.context.object
    if silk:
        sub = p.modifiers.new("s", "SUBSURF"); sub.levels = 6; sub.subdivision_type = "SIMPLE"
        for i, (sc, st, d) in enumerate([(0.9, 0.0, 0.10), (0.6, 1.3, 0.06), (1.7, 0.4, 0.035)]):
            tx = bpy.data.textures.new(f"t{i}", "CLOUDS"); tx.noise_scale = sc
            dm = p.modifiers.new(f"d{i}", "DISPLACE"); dm.texture = tx; dm.strength = d * 1.2
        smooth(p)
    worldcol(color_hex)
    m = mat("bd", hexc(color_hex), rough=0.38 if silk else 0.7, sheen=0.25 if silk else 0.0, img=img, scale=3)
    assign(p, m)
    return p

def lights(key=900, warm=True):
    bpy.ops.object.light_add(type="AREA", location=(-3.5, -3, 5)); k = bpy.context.object
    k.data.energy = key; k.data.size = 4; k.rotation_euler = (math.radians(40), math.radians(-25), math.radians(-40))
    k.data.color = (1, 0.93, 0.85) if warm else (1, 1, 1)
    bpy.ops.object.light_add(type="AREA", location=(4, 2, 3)); f = bpy.context.object
    f.data.energy = key * 0.35; f.data.size = 5; f.rotation_euler = (math.radians(-50), math.radians(40), 0)
    bpy.ops.object.light_add(type="AREA", location=(0, 4, 6)); r = bpy.context.object
    r.data.energy = key * 0.5; r.data.size = 3; r.rotation_euler = (math.radians(-35), 0, 0)

def camera(loc, target, lens=85, fstop=2.8, focus=None):
    bpy.ops.object.camera_add(location=loc); c = bpy.context.object
    d = Vector(target) - Vector(loc); c.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.data.lens = lens
    c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop
    c.data.dof.focus_distance = focus or d.length
    bpy.context.scene.camera = c

def sphere(loc, r, m, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2)
    return assign(smooth(bpy.context.object), m)

def torus(loc, R, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, rotation=rot, major_segments=96, minor_segments=24)
    return assign(smooth(bpy.context.object), m)

def cut_gem(loc, r, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r, radius2=r * 0.55, depth=r * 0.5, location=(loc[0], loc[1], loc[2] + r * 0.25), rotation=rot)
    a = assign(bpy.context.object, m)
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=r, radius2=0, depth=r * 0.9, location=(loc[0], loc[1], loc[2] - r * 0.45), rotation=(math.pi + rot[0], rot[1], rot[2]))
    assign(bpy.context.object, m)
    return a

def render(name):
    bpy.context.scene.render.filepath = OUT + name + ".png"
    bpy.ops.render.render(write_still=True)

# ---------------- scenes ----------------
def jhumka(x, y, z, g, p, gm, tilt):
    root = []
    bpy.ops.mesh.primitive_cone_add(vertices=64, radius1=0.42, radius2=0.12, depth=0.5, location=(x, y, z))
    bell = smooth(assign(bpy.context.object, g))
    sol = bell.modifiers.new("s", "SOLIDIFY"); sol.thickness = 0.03
    bv = bell.modifiers.new("b", "BEVEL"); bv.width = 0.01
    root.append(bell)
    sphere((x, y, z + 0.32), 0.17, g)
    cut_gem((x, y, z + 0.32), 0.1, gm)
    for k in range(18):
        a = k / 18 * math.tau
        sphere((x + math.cos(a) * 0.44, y + math.sin(a) * 0.44, z - 0.3), 0.045, p, 16)
    for k in range(24):
        a = k / 24 * math.tau
        sphere((x + math.cos(a) * 0.30, y + math.sin(a) * 0.30, z - 0.05), 0.022, g, 12)
    torus((x, y, z + 0.62), 0.13, 0.018, g, rot=(math.pi / 2, 0, 0))
    return root

def scene_jhumka():
    reset(); backdrop("#D9A7A0"); lights(700)
    g, p, gm = GOLD(), pearl(), gem((0.75, 0.03, 0.08))
    # stand: two posts and a bar
    bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=3.2, location=(0, 0.3, 2.6), rotation=(0, math.pi / 2, 0)); assign(smooth(bpy.context.object), g)
    for x in (-1.55, 1.55):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.04, depth=2.6, location=(x, 0.3, 1.3)); assign(smooth(bpy.context.object), g)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.3, depth=0.06, location=(x, 0.3, 0.03)); assign(smooth(bpy.context.object), g)
    for x in (-0.6, 0.6):
        jhumka(x, 0.3, 1.55, g, p, gm, 0)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.012, depth=0.5, location=(x, 0.3, 2.35)); assign(bpy.context.object, g)
    sphere((1.0, -0.9, 0.09), 0.09, p, 24); sphere((-1.1, -1.0, 0.07), 0.07, p, 24)
    camera((0, -4.6, 2.0), (0, 0.3, 1.45), lens=60, fstop=2.4)
    render("jhumka")

def scene_necklace():
    reset(); backdrop("#1F3B4D"); lights(800)
    p, g, gm = pearl(), GOLD(), gem((0.02, 0.45, 0.15))
    n = 70
    for i in range(n):
        t = i / n * math.tau
        x, y = 1.35 * math.sin(t), 1.0 * math.cos(t) + 0.2
        sphere((x, y, 0.1), 0.085, p, 24)
    sphere((0, -0.95, 0.16), 0.14, g)
    cut_gem((0, -1.3, 0.2), 0.22, gm)
    torus((0, -1.3, 0.12), 0.25, 0.04, g, rot=(0,0,0))
    camera((0, -4.8, 4.4), (0, -0.2, 0.1), lens=50, fstop=3.2)
    render("necklace")

def scene_bangles():
    reset(); backdrop("#F1E3CF"); lights(650)
    g = GOLD(); rub = gem((0.65, 0.02, 0.05)); em = gem((0.02, 0.5, 0.2))
    for i in range(5):
        rot = (math.radians(70 + i * 3), math.radians(i * 4), math.radians(-10 + i * 6))
        z = 0.72
        torus((-0.4 + i * 0.22, 0.0, z), 0.75, 0.06, g, rot=rot)
    torus((0.9, -0.9, 0.08), 0.75, 0.07, g)
    for k in range(16):
        a = k / 16 * math.tau
        cut_gem((0.9 + math.cos(a) * 0.75, -0.9 + math.sin(a) * 0.75, 0.16), 0.07, rub if k % 2 else em)
    camera((0.6, -5, 3.0), (0.2, -0.3, 0.55), lens=60, fstop=2.2)
    render("bangles")

def scene_ring():
    reset(); backdrop("#B9D3CB"); lights(600)
    g = GOLD(); em = gem((0.05, 0.8, 0.35)); dia = gem((1, 1, 1))
    torus((0, 0, 0.47), 0.48, 0.06, g, rot=(math.radians(80), 0, math.radians(20)))
    cut_gem((0.05, 0.1, 1.1), 0.2, em, rot=(math.radians(-25), 0, 0))
    for k in range(10):
        a = k / 10 * math.tau
        sphere((0.05 + math.cos(a) * 0.25, 0.1 + math.sin(a) * 0.25, 1.0), 0.045, pearl(), 16)
    sphere((1.1, 0.6, 0.35), 0.12, g); sphere((-1.0, 0.9, 0.35), 0.09, pearl())
    camera((0, -4.0, 3.2), (0, 0, 0.7), lens=70, fstop=2.0)
    render("ring")

def fold(loc, size, img, rot_z, scale=1.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object; o.scale = size; o.rotation_euler = (0, 0, rot_z)
    bpy.ops.object.transform_apply(scale=True)
    bv = o.modifiers.new("b", "BEVEL"); bv.width = min(size) * 0.9; bv.segments = 6
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.uv.cube_project(cube_size=1.0); bpy.ops.object.mode_set(mode="OBJECT")
    smooth(o)
    assign(o, mat(img, (1, 1, 1), rough=0.75, sheen=0.6, img=img, scale=scale))
    return o

def scene_fold(name, imgs, bg, tag=True, bdimg=None):
    reset(); backdrop(bg, silk=True); lights(750)
    z = 0.02
    n = len(imgs)
    for i, im in enumerate(imgs):
        th = 0.07
        fold((0.12 * i, -0.1 * i, z + th), (1.15 - i * 0.1, 1.4 - i * 0.12, th), im, math.radians(-10 + i * 9), 0.45)
        z += th * 2
    if tag:
        bpy.ops.mesh.primitive_cube_add(location=(0.85, -0.95, z + 0.02)); t = bpy.context.object
        t.scale = (0.26, 0.15, 0.008); t.rotation_euler = (0, 0, math.radians(25))
        assign(t, mat("tag", (0.97, 0.94, 0.88), rough=0.6))
        torus((1.0, -0.88, z + 0.03), 0.045, 0.012, GOLD())
    sphere((-1.25, -1.0, 0.07), 0.07, pearl(), 24); sphere((-1.05, -1.2, 0.06), 0.06, pearl(), 24)
    camera((0.3, -3.9, 3.4), (0.15, -0.1, 0.2), lens=50, fstop=3.5)
    render(name)

def scene_hero():
    reset(res=(1600, 640), samples=64); backdrop("#E7D2C4"); lights(800)
    p, g = pearl(), GOLD()
    for i in range(3):
        fold((-2.2 + i * 0.3, 0.4 - i * 0.05, 0.09 + i * 0.18), (1.0, 1.2, 0.09), ["chikan_white", "paisley_mustard", "floral_rose"][i], math.radians(-12 + i * 9), 0.45)
    n = 54
    for i in range(n):
        t = i / n * math.tau
        sphere((1.0 + 0.9 * math.sin(t), 0.1 + 0.7 * math.cos(t), 0.07), 0.06, p, 20)
    for i in range(3):
        torus((2.6 + i * 0.12, 0.3, 0.56), 0.55, 0.05, g, rot=(math.radians(72 + i * 4), 0, math.radians(-20 + i * 8)))
    camera((0.2, -6.2, 4.0), (0.2, 0.1, 0.35), lens=50, fstop=3.2)
    render("hero")

SCENES = {"jhumka": scene_jhumka, "necklace": scene_necklace, "bangles": scene_bangles, "ring": scene_ring, "hero": scene_hero,
          "fold_rose": lambda: scene_fold("fold_rose", ["plain_cream", "chikan_peach", "floral_rose"], "#E8CFC9"),
          "fold_mint": lambda: scene_fold("fold_mint", ["plain_sage", "chikan_white", "floral_mint"], "#D5E3DC"),
          "fold_navy": lambda: scene_fold("fold_navy", ["plain_black", "plain_cream", "floral_navy"], "#DCD3C6"),
          "fold_mustard": lambda: scene_fold("fold_mustard", ["plain_maroon", "chikan_white", "paisley_mustard"], "#E9D9C3"),
          "fold_teal": lambda: scene_fold("fold_teal", ["plain_cream", "stripe_lilac", "paisley_teal"], "#D9DCE6"),
          "fold_lilac": lambda: scene_fold("fold_lilac", ["plain_cream", "chikan_white", "stripe_lilac"], "#E5D9E6")}

if __name__ == "__main__":
    for n in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else SCENES:
        SCENES[n]()
