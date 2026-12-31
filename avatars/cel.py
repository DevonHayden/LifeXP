"""Draws a figure like anime art: flat tones with a soft gradient, clean lines, and a drawn face."""
import sys, math, os, subprocess, tempfile
import bpy, numpy as np, OpenImageIO as oiio
from PIL import Image
from scipy import ndimage as nd
from mathutils import Vector
from shapes import P, mesh
import anime, animals

TURN = math.radians(-20)
# material: lit, shadow, deep shadow
TONES = dict(skin=("E9B48C", "C4805F", "9C5A47"), hair=("3A2F35", "221A22", "141016"), top=("C9CED8", "959DB0", "6C748A"), top_rib=("B7BDCA", "868EA2", "626A80"),
             sweats=("8F96A8", "646B80", "474D61"), sweats_rib=("80879A", "5A6176", "40465A"), shoe=("F4F6FA", "B4BCCD", "8790A6"), fur=("8C96AB", "5B6480", "434A63"), fur_light=("F1F4FA", "B9C2D6", "8E98B2"), fur_dark=("454C60", "2C3143", "1E2230"), nose=("2A2730", "17151C", "17151C"),
             iris=("F2B53C", "D98A22", "B96A18"), eye=("120C10",) * 3, glint=("FFFFFF",) * 3, sole=("FFFFFF", "C3CAD8", "949DB1"))

TOPS = dict(
    tee=dict(top=("3A3F4C", "20232D", "15171E"), accent=("F2F4F9", "A9B1C4", "8089A0")),
    longsleeve=dict(top=("3E9A74", "23634F", "17443A")),
    tank=dict(top=("EE5A45", "A8322F", "742226")),
)

def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255

def passes(parts, w, h, loc, target, lens, step):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"; s.cycles.samples = 1; s.cycles.use_denoising = False; s.cycles.max_bounces = 0
    s.cycles.pixel_filter_type = "BOX"; s.cycles.filter_width = .01
    s.render.resolution_x, s.render.resolution_y = w, h; s.render.film_transparent = True
    vl = s.view_layers[0]
    vl.use_pass_position = vl.use_pass_normal = vl.use_pass_object_index = vl.use_pass_z = True
    s.view_settings.view_transform = "Raw"
    s.render.image_settings.media_type = "MULTI_LAYER_IMAGE"; s.render.image_settings.file_format = "OPEN_EXR_MULTILAYER"
    s.render.image_settings.color_depth = "32"
    l = bpy.data.lights.new("sun", "SUN"); l.energy = math.pi; l.angle = 0
    o = bpy.data.objects.new("sun", l); s.collection.objects.link(o)
    o.rotation_euler = Vector((.52, .62, -.72)).to_track_quat("-Z", "Y").to_euler()
    m = bpy.data.materials.new("white"); m.use_nodes = True
    n = m.node_tree; n.nodes.clear(); d = n.nodes.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value = (1, 1, 1, 1)
    out = n.nodes.new("ShaderNodeOutputMaterial"); n.links.new(d.outputs[0], out.inputs[0])
    root = bpy.data.objects.new("root", None); s.collection.objects.link(root); root.rotation_euler[2] = TURN
    names = list(parts)
    for i, name in enumerate(names):
        _, lo, hi, f = parts[name]
        size = max(b - a for a, b in zip(lo, hi)); st = step if size > .42 else step * .62 if size > .2 else step * .45
        p = P(lo, hi, st); v = f(p)
        for ax in range(3):
            k = [slice(None)] * 3
            for e in (0, -1): k[ax] = e; v[tuple(k)] = np.maximum(v[tuple(k)], st)
        if v.min() >= 0: print("EMPTY", name); continue
        vs, fs = mesh(p, v)
        me = bpy.data.meshes.new(name); me.from_pydata(vs.tolist(), [], fs.tolist()); me.update()
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.materials.append(m)
        ob = bpy.data.objects.new(name, me); ob.parent = root; ob.pass_index = i + 1; s.collection.objects.link(ob)
        sm = ob.modifiers.new("s", "CORRECTIVE_SMOOTH"); sm.iterations = 5; sm.use_only_smooth = True
    c = bpy.data.cameras.new("c"); c.lens = lens; o = bpy.data.objects.new("c", c); s.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); s.camera = o
    s.render.filepath = os.path.join(tempfile.gettempdir(), f"pass{os.getpid()}.exr"); bpy.ops.render.render(write_still=True)
    got = {}
    f = oiio.ImageInput.open(s.render.filepath); i = 0
    while f.seek_subimage(i, 0):
        sp = f.spec(); a = f.read_image(i, 0, 0, sp.nchannels, "float")
        for k, ch in enumerate(sp.channelnames): got[(sp.getattribute("name") or "") + "/" + ch] = a[..., k]
        i += 1
    f.close(); os.remove(s.render.filepath)
    def find(*keys):
        for k, v in got.items():
            if all(x.lower() in k.lower() for x in keys): return v
        raise KeyError((keys, list(got)))
    idx = np.rint(find("index", ".X") if any("index.x" in k.lower() for k in got) else find("index")).astype(int)
    pos = np.stack([find("position", "." + a) for a in "XYZ"], -1); nor = np.stack([find("normal", "." + a) for a in "XYZ"], -1)
    lit = find("combined", ".R") if any("combined" in k.lower() for k in got) else find("/R")
    dep = find("depth") if any("depth" in k.lower() for k in got) else find(".Z")
    return names, idx, pos, nor, lit, dep

def soft(x, a, b): 
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def draw(kind, top, out, q=1.0, view="full"):
    k = 3
    tones = {**TONES, **TOPS.get(top, {})}
    w, h = (900, 1200) if view == "full" else (900, 900)
    w, h = int(w * q) * k, int(h * q) * k
    cam = ((0, -5.2, .95), (.09, 0, .47), 118) if kind == "wolf" else ((0, -7.2, 1.20), (.0, 0, .93), 122) if view == "full" else ((0, -4, 1.66), (0, 0, 1.62), 330)
    parts = animals.wolf() if kind == 'wolf' else anime.person(kind, top)
    names, idx, pos, nor, lit, dep = passes(parts, w, h, *cam, .0045)
    unit = h / 1200 if view == "full" else h / 440     # pixels per drawing unit
    solid = idx > 0
    mats = [None] + [parts[n][0] for n in names]
    # smooth the light a little so shadow edges are clean, separately on each part
    light = lit.copy()
    sig = 1.6 * unit
    blur = np.zeros_like(lit)
    for i in np.unique(idx[solid]):
        a = idx == i; ys, xs = np.where(a); pad = int(4 * sig) + 1
        sl = slice(max(ys.min() - pad, 0), ys.max() + pad), slice(max(xs.min() - pad, 0), xs.max() + pad)
        num = nd.gaussian_filter((light[sl] * a[sl]).astype(np.float32), sig); den = nd.gaussian_filter(a[sl].astype(np.float32), sig)
        r = num / np.maximum(den, 1e-4); blur[sl][a[sl]] = r[a[sl]]
    col = np.zeros((*idx.shape, 3))
    e = .035
    face_i = names.index("head") + 1
    person = kind != "wolf"
    for i, m in enumerate(mats):
        if not m: continue
        a = idx == i
        if not a.any(): continue
        c0, c1, c2 = map(rgb, tones[m])
        v = blur[a][:, None]
        t1, t2 = {"hair": (.42, .10), "skin": (.30, .02)}.get(m, (.40, .06))
        lit_ = soft(v, t1 - e, t1 + e); mid = soft(v, t2 - e * .6, t2 + e * .6)
        base = c0 * (.93 + .10 * np.clip(v, 0, 1))                       # gentle gradient inside the lit tone
        sh = c1 * (.95 + .12 * np.clip(v / t1, 0, 1))
        dark = c1 * .45 + c2 * .55
        col[a] = np.where(lit_ > 0, sh * (1 - lit_) + base * lit_, sh * mid + dark * (1 - mid)) if True else base
    view_dir = np.array(cam[0]) - pos; view_dir /= np.linalg.norm(view_dir, axis=-1, keepdims=True) + 1e-9
    facing = (nor * view_dir).sum(-1)
    # cool rim light from behind on the right
    rim = soft(1 - facing, .62, .78) * soft(nor[..., 0], .25, .5) * solid * ((idx != face_i) | (not person))
    rim_c = np.array([.80, .90, 1.0])
    col = col * (1 - .42 * rim[..., None]) + rim_c * .42 * rim[..., None]
    # hair shine: a band around the crown
    hair = np.isin(idx, [i for i, m in enumerate(mats) if m == "hair"])
    if person:
        c, s_ = math.cos(-TURN), math.sin(-TURN)
        lx = pos[..., 0] * c - pos[..., 1] * s_; ly = pos[..., 0] * s_ + pos[..., 1] * c; lz = pos[..., 2]
        wave = .010 * np.sin(np.arctan2(lx, -ly) * 13) + .005 * np.sin(np.arctan2(lx, -ly) * 29)
        band = soft(.012 - abs(lz - (anime.HEAD + .083) - wave), -.001, .001) * soft(blur, .30, .5) * hair
        col = col * (1 - .55 * band[..., None]) + rgb("8C7F92") * .55 * band[..., None]
        # the face, from a flat drawing laid on the front of the head
        art = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"face-{kind}.png")).convert("RGBA"); A = np.asarray(art, float) / 255
        a = idx == face_i; u = (lx[a] + .11) / .22 * (A.shape[1] - 1); vv = (anime.HEAD + .11 - lz[a]) / .25 * (A.shape[0] - 1)
        pm = np.concatenate([A[..., :3] * A[..., 3:], A[..., 3:]], -1)
        smp = np.stack([nd.map_coordinates(pm[..., j], [vv, u], order=1, mode="constant") for j in range(4)], -1)
        smp *= (ly[a] < -.02)[:, None]
        col[a] = col[a] * (1 - smp[:, 3:]) + smp[:, :3]
    # lines: heavier around the outside, finer between parts and along folds
    def edge(mask_diff): return mask_diff
    dx = lambda a: np.abs(np.diff(a, axis=1, append=a[:, -1:])); dy = lambda a: np.abs(np.diff(a, axis=0, append=a[-1:]))
    sil = (dx(solid.astype(int)) + dy(solid.astype(int))) > 0
    skin_arm = {n for n in names if n.startswith('hand')} if 'arms' in names else set()
    group = np.array([0] + [names.index('arms') + 1 if n in skin_arm else i + 1 for i, n in enumerate(names)])
    g = group[idx]
    parts_e = ((dx(g) + dy(g)) > 0) & ~sil
    dz = np.where(solid, dep, 0); step_ = ((dx(dz) + dy(dz)) > .016) & (dep < 100) & ~sil & ((idx != face_i) | (not person))
    crease = np.zeros_like(solid)
    r = max(1, int(1.2 * unit))
    for ax in (0, 1):
        n2 = np.roll(nor, r, ax); same = (np.roll(idx, r, ax) == idx) & solid
        crease |= ((nor * n2).sum(-1) < .80) & same
    crease &= ~np.isin(idx, [face_i])
    dist = lambda m: nd.distance_transform_edt(~m)
    lw = lambda m, wpx: 1 - soft(dist(m), wpx * unit - .8, wpx * unit + .8)
    line = np.maximum(lw(sil, 1.55), lw(parts_e | step_, 1.0))
    if crease.any(): line = np.maximum(line, .0 * crease)
    ink = np.zeros_like(col) + rgb("17131C")
    near = nd.distance_transform_edt(~solid, return_distances=False, return_indices=True)
    full = col[near[0], near[1]]
    inked = full * .22 + ink * .78
    alpha = np.maximum(solid, line * (dist(solid) < 3 * unit))
    final = full * (1 - line[..., None]) + inked * line[..., None]
    im = np.concatenate([final * alpha[..., None], alpha[..., None]], -1)
    im = im.reshape(h // k, k, w // k, k, 4).mean((1, 3))
    im[..., :3] /= np.maximum(im[..., 3:], 1e-4)
    Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), "RGBA").save(out)

if __name__ == "__main__":
    draw(sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5])
