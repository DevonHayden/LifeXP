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
TONES = dict(skin=("E9B48C", "C4805F", "9C5A47"), hair=("3A2F35", "221A22", "141016"), top=("343843", "1E2028", "1E2028"), top_rib=("2B2E38", "191B22", "191B22"),
             sweats=("2A2D37", "181A21", "181A21"), sweats_rib=("23262F", "15171D", "15171D"), shoe=("F4F6FA", "B4BCCD", "8790A6"), fur=("8C96AB", "5B6480", "434A63"), fur_light=("F1F4FA", "B9C2D6", "8E98B2"), fur_dark=("454C60", "2C3143", "1E2230"), nose=("2A2730", "17151C", "17151C"),
             iris=("F2B53C", "D98A22", "B96A18"), eye=("120C10",) * 3, glint=("FFFFFF",) * 3, sole=("FFFFFF", "C3CAD8", "949DB1"))

TOPS = dict(
    tee=dict(top=("F1F3F8", "B9C1D2", "B9C1D2"), accent=("2F3440", "1C1F28", "1C1F28")),
    longsleeve=dict(top=("3E9A74", "23634F", "17443A")),
    tank=dict(top=("EE5A45", "A8322F", "742226")),
)

def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255

def passes(parts, w, h, loc, target, lens, step, person):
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
        if person: vs = anime.pose(name, vs)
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
    names, idx, pos, nor, lit, dep = passes(parts, w, h, *cam, .0045, kind != "wolf")
    unit = h / 1200 if view == "full" else h / 440     # pixels per drawing unit
    solid = idx > 0
    mats = [None] + [parts[n][0] for n in names]
    # smooth the light a little so shadow edges are clean, separately on each part
    light = lit.copy()
    # broad light decides the two tones; what it leaves out is the folds, drawn as lines
    sig = 5.0 * unit
    blur = np.zeros_like(lit); fine = np.zeros_like(lit)
    for i in np.unique(idx[solid]):
        a = idx == i; ys, xs = np.where(a); pad = int(4 * sig) + 1
        sl = slice(max(ys.min() - pad, 0), ys.max() + pad), slice(max(xs.min() - pad, 0), xs.max() + pad)
        for target, size in ((blur, sig if mats[i] not in ("skin", "hair") else sig * .5), (fine, 1.2 * unit)):
            num = nd.gaussian_filter((light[sl] * a[sl]).astype(np.float32), size); den = nd.gaussian_filter(a[sl].astype(np.float32), size)
            r = num / np.maximum(den, 1e-4); target[sl][a[sl]] = r[a[sl]]
    col = np.zeros((*idx.shape, 3))
    face_i = names.index("head") + 1
    person = kind != "wolf"
    for i, m in enumerate(mats):
        if not m: continue
        a = idx == i
        if not a.any(): continue
        c0, c1, _ = map(rgb, tones[m])
        v = blur[a][:, None]
        cutoff = {"hair": .36, "skin": .22}.get(m, .26)
        if m in ("top", "sweats"):      # a shadow too small to read as one is only a smudge
            spots, _ = nd.label(a & (blur < cutoff + .02))
            small = np.bincount(spots.ravel()) < (26 * unit) ** 2
            v = np.where(small[spots[a]][:, None], 1, v)
        lit_ = soft(v, cutoff - .012, cutoff + .012)
        col[a] = c1 * (1 - lit_) + c0 * lit_
    # hair shine: a band around the crown
    hair = np.isin(idx, [i for i, m in enumerate(mats) if m == "hair"])
    if person:
        c, s_ = math.cos(-TURN), math.sin(-TURN)
        lx = pos[..., 0] * c - pos[..., 1] * s_; ly = pos[..., 0] * s_ + pos[..., 1] * c; lz = pos[..., 2]
        flat = anime.pose("head", np.stack([lx, ly, lz], -1).reshape(-1, 3), undo=True).reshape(*lx.shape, 3)
        lx, ly, lz = flat[..., 0], flat[..., 1], flat[..., 2]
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
    folds = np.isin(idx, [i for i, m in enumerate(mats) if m in ("top", "sweats")]) & (blur - fine > .17)
    folds = nd.binary_opening(folds, iterations=max(1, int(.5 * unit)))
    dist = lambda m: nd.distance_transform_edt(~m)
    lw = lambda m, wpx: 1 - soft(dist(m), wpx * unit - .8, wpx * unit + .8)
    line = np.maximum(lw(sil, 1.55), lw(parts_e | step_, 1.0))
    line = np.maximum(line, .75 * nd.gaussian_filter(folds.astype(float), .5 * unit))
    ink = np.zeros_like(col) + rgb("0B0A0F")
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
