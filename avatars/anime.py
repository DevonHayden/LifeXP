"""The people, in anime proportions. Units are metres, z is up, -y is the front."""
import numpy as np
from shapes import *

HEAD = 1.66
S = {
    "man": dict(shoulder=.196, chest=.166, waist=.142, hip=.146, arm=.047, leg=.080, neck=.049, jaw=.062),
    "woman": dict(shoulder=.160, chest=.136, waist=.108, hip=.146, arm=.037, leg=.076, neck=.037, jaw=.049),
}


def crease(p, pts, width, depth, front=True):
    """A fold: a groove along a line drawn on the front (or back), fading at both ends."""
    out = np.zeros_like(p.x)
    side = (p.y < .02) if front else (p.y > -.02)
    n = len(pts) - 1
    for i, ((x0, z0), (x1, z1)) in enumerate(zip(pts, pts[1:])):
        dx, dz = x1 - x0, z1 - z0
        t = np.clip(((p.x - x0) * dx + (p.z - z0) * dz) / (dx * dx + dz * dz), 0, 1)
        q = np.hypot(p.x - x0 - t * dx, p.z - z0 - t * dz)
        u = (i + t) / n
        w = width * (.35 + 1.3 * u * (1 - u) * 2)
        out = np.maximum(out, np.exp(-(q / w) ** 2) * np.sin(np.pi * np.clip(u * .9 + .05, 0, 1)))
    return depth * out * side


def pose(name, v, undo=False):
    """Moves points from standing straight into a relaxed stance. The head stays rigid,
    so undo can find where the flat face goes."""
    v = np.array(v, float)
    turn, tilt, pivot = np.radians(9), np.radians(-3.5), np.array([0, .01, 1.50])
    cz, sz, cy, sy = np.cos(turn), np.sin(turn), np.cos(tilt), np.sin(tilt)
    R = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @ np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    if undo:
        return (v - pivot) @ R + pivot
    head = (v - pivot) @ R.T + pivot
    if name in ("head", "hair"):
        return head
    x, z = v[:, 0].copy(), v[:, 2].copy()
    ease = lambda a, c: (lambda t: t * t * (3 - 2 * t))(np.clip((z - a) / (c - a), 0, 1))
    v[:, 0] += -.026 * ease(.10, .92) * (1 - ease(.95, 1.40))          # weight on one leg
    v[:, 2] += x * .055 * ease(1.05, 1.36) - x * .05 * ease(.60, .88) * (1 - ease(.92, 1.05))
    if name == "neck":
        w = ease(1.45, 1.56)[:, None]
        return v * (1 - w) + head * w
    return v


def arm_points(b, s, g=0.0):
    x, r = b["shoulder"], b["arm"]
    if s < 0:    # this hand is in a pocket
        return [(-(x - .030), .012, 1.398, r + .006 + g), (-(x + .088), .062, 1.172, r - .002 + g), (-(b["hip"] + .030), -.034, .962, r - .012 + g)]
    return [(s * (x - .030), .012, 1.398, r + .006 + g), (s * (x + .052), .026, 1.165, r - .002 + g), (s * (x + .060), -.050, .950, r - .012 + g)]


def upper(p, b, g=0.0, low=.93):
    c, w, h = b["chest"], b["waist"], b["hip"]
    d = torso(p, [(low, h + g, .100 + g, .004), (1.02, (w + h) / 2 + g, .096 + g, .002), (1.12, w + g, .094 + g, .0), (1.27, c + g, .108 + g, -.004),
                  (1.38, c + .012 + g, .104 + g, .002), (1.435, c * .88 + g, .084 + g, .008), (1.475, c * .55 + g, .064 + g, .012), (1.51, .052 + g, .050 + g, .014)])
    if b is S["woman"]:
        for s in (-1, 1):
            d = join(d, ell(p, (s * .058, -.066, 1.290), (.062 + g, .060 + g, .060 + g)), .05)
    return d


def head_shape(b):
    j = b["jaw"]

    def f(p):
        d = ell(p, (0, .012, HEAD + .012), (.092, .108, .106))
        face = path(p, [(0, -.030, HEAD - .020, .074), (0, -.050, HEAD - .076, j - .013), (0, -.074, HEAD - (.118 if j > .055 else .107), .017 if j > .055 else .019)], .03, .95)
        d = join(d, face, .035)
        for s in (-1, 1):
            d = join(d, path(p, [(s * .058 * j / .062 ** 1, .004, HEAD - .030, .030), (s * .046 * (j / .062) ** 1.5, -.030, HEAD - .086, .022 * (j / .062) ** 2)], .02), .03)   # jaw corners
            d = d + .006 * np.exp(-(((p.x - s * .042) / .024) ** 2 + ((p.z - HEAD + .022) / .017) ** 2)) * (p.y < 0)      # eye hollows
            ear = cut(ell(p, (s * .094, .014, HEAD - .024), (.012, .024, .034)), ell(p, (s * .105, .004, HEAD - .022), (.010, .013, .022)), .006)
            d = join(d, ear, .008)
        k = .114 if j > .055 else .108
        nose = path(p, [(0, -.098, HEAD - .020, .004), (0, -k, HEAD - .056, .0055), (0, -.098, HEAD - .064, .004)], .008)
        d = join(d, nose, .012)
        return d
    return f


def person(kind, top):
    b = S[kind]
    parts = {"head": ("skin", (-.13, -.15, 1.50), (.13, .15, 1.80), head_shape(b))}
    parts["neck"] = ("skin", (-.16, -.14, 1.36), (.16, .14, 1.62), lambda p: join(cap(p, (0, .022, 1.40), (0, .012, 1.60), b["neck"] + .004, b["neck"] - .002), upper(p, b, -.008), .03))
    (hair_man if kind == "man" else hair_woman)(parts)
    for s in (-1, 1):
        hand(parts, b, s, top in ("tee", "tank"))
    legs(parts, b)
    {"hoodie": hoodie}.get(top, shirt)(parts, b, top)
    return parts


def spike(p, root, mid, tip, r):
    """A lock of hair: thick at the root, pointed at the tip."""
    root, mid, tip = map(np.array, (root, mid, tip))
    pts = []
    for t in np.linspace(0, 1, 6):
        c = (1 - t) ** 2 * root + 2 * t * (1 - t) * mid + t * t * tip
        pts.append((*c, max(r * (1 - t ** 1.7), .0012)))
    return path(p, pts, .006)


def hair_man(parts):
    H = HEAD
    locks = []
    # fringe, falling over the forehead to one side
    for x0, x1, z1, r in ((-.066, -.092, -.030, .021), (-.044, -.066, .004, .022), (-.018, -.034, -.010, .024), (.010, -.006, .012, .023), (.034, .030, -.002, .023), (.056, .062, .006, .021), (.074, .092, -.030, .020)):
        locks.append(((x0 * .9 + .012, -.062, H + .108), (x0 * 1.15, -.128, H + .085), (x1, -.112 + abs(x1) * .35, H + z1 + .012), r))
    # crown and sides, swept up and back
    for a, up, out, r in ((-78, .012, .022, .033), (-52, .046, .030, .036), (-26, .070, .026, .036), (0, .080, .020, .036), (26, .068, .028, .036), (52, .042, .030, .036), (78, .008, .022, .033)):
        c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
        for y, k in ((-.035, 1.0), (.030, 1.05), (.085, .9)):
            root = (s * .060, y * .8, H + .030 + c * .062)
            locks.append((root, (s * (.108 + out * .4), y, H + .040 + c * .108 * k), (s * (.112 + out) + .012, y * 1.35 + .012, H + .036 + c * .100 * k + up * .62), r))
    for s in (-1, 1):   # in front of the ears and down the neck
        locks.append(((s * .080, -.030, H + .055), (s * .106, -.050, H + .010), (s * .092, -.052, H - .050), .020))
        for y, z, x in ((.055, -.062, .084), (.095, -.076, .050)):
            locks.append(((s * .070, y * .8, H + .020), (s * (x + .030), y + .022, H - .030), (s * (x + .010), y + .020, H + z), .030))
    locks.append(((0, .080, H + .02), (0, .135, H - .03), (.01, .112, H - .085), .032))

    def f(p):
        d = both(ell(p, (0, .020, H + .024), (.103, .116, .108)), (H + .050 - np.clip((p.y + .060) / .06, 0, 1) * .11) - p.z, .012)
        for lock in locks:
            d = join(d, spike(p, *lock), .005)
        return d
    parts["hair"] = ("hair", (-.21, -.19, H - .16), (.21, .22, H + .22), f)


def hair_woman(parts):
    H = HEAD
    locks = []
    # fringe swept to one side
    for x0, x1, z1, r in ((-.070, -.090, -.050, .020), (-.050, -.068, -.012, .022), (-.026, -.040, .010, .023), (.002, .000, .026, .022), (.030, .044, .018, .022), (.054, .070, -.012, .021), (.074, .092, -.055, .020)):
        locks.append(((x0 * .7 + .015, -.050, H + .122 - 5 * x0 * x0), (x0 * 1.2, -.130, H + .100 - 5 * x0 * x0), (x1, -.108 + abs(x1) * .38, H + z1 + .006), r))
    for s in (-1, 1):   # long locks in front of the shoulders, then the sides
        locks.append(((s * .076, -.040, H + .050), (s * .112, -.056, H - .040), (s * .088, -.070, H - .235), .021))
        locks.append(((s * .084, -.010, H + .040), (s * .124, -.010, H - .080), (s * .112, -.030, H - .300), .026))
    for x in (-.090, -.060, -.030, 0, .030, .060, .090):   # down the back
        locks.append(((x * .8, .085, H + .030), (x * 1.35, .150, H - .160), (x * 1.45 + .012, .120, H - .400 + abs(x) * .5), .042))

    def f(p):
        d = both(ell(p, (0, .020, H + .024), (.106, .122, .124)), (H + .052 - np.clip((p.y + .060) / .06, 0, 1) * .16) - p.z, .012)
        for lock in locks:
            d = join(d, spike(p, *lock), .006)
        return d
    parts["hair"] = ("hair", (-.19, -.19, H - .44), (.19, .24, H + .17), f)


def hand(parts, b, s, bare):
    wx, wy, wz, _ = arm_points(b, s)[2]
    r = b["arm"]
    if s < 0:
        parts["hand-1"] = ("skin", (wx - .07, wy - .09, wz - .13), (wx + .10, wy + .08, wz + .11), lambda p: path(
            p, [(wx, wy, wz + .02, r - .016), (wx + .010, wy - .004, wz - .020, r - .016), (wx + .040, wy - .008, wz - .085, .030)], .02))
        return

    def f(p):
        d = cap(p, (wx, wy, wz + (.02 if bare else .005)), (wx, wy - .006, wz - .010), r - .016, r - .020)
        d = join(d, ell(p, (wx - s * .001, wy - .012, wz - .052), (.019, .035, .042)), .02)
        for fy, fl, bend in ((-.031, .046, .030), (-.011, .052, .034), (.009, .048, .036), (.027, .040, .036)):
            d = join(d, path(p, [(wx + s * .002, wy - .010 + fy * .95, wz - .072, .0125), (wx - s * .002, wy - .013 + fy, wz - .074 - fl * .75, .0118), (wx - s * bend, wy - .010 + fy, wz - .076 - fl, .0095)], .004), .006)
        return join(d, path(p, [(wx - s * .004, wy - .034, wz - .028, .0125), (wx - s * .012, wy - .054, wz - .062, .0115), (wx - s * .020, wy - .052, wz - .098, .0085)], .005), .010)
    parts[f"hand{s}"] = ("skin", (wx - .07, wy - .11, wz - .18), (wx + .07, wy + .08, wz + .11), f)


def legs(parts, b):
    r, wide = b["leg"], .094 if b is S["man"] else .082
    foot = {-1: wide - .012, 1: wide + .022}    # the relaxed leg stands further out

    def sweats(p):
        d = torso(p, [(.80, b["hip"] - .030, .070, .004), (.86, b["hip"] + .004, .096, .004), (.93, b["hip"] + .008, .102, .004), (1.02, b["waist"] - .004, .088, .002)])
        px, py, pz, _ = arm_points(b, -1)[2]
        d = join(d, ell(p, (px + .040, py - .006, pz - .095), (.040, .046, .062)), .04)      # the hand in the pocket
        for s in (-1, 1):
            out = foot[s]
            leg = path(p, [(s * (wide - .012), .004, .880, r + .014), (s * (wide + (out - wide) * .6 + .008), -.010 - (.022 if s > 0 else 0), .500, r - .008), (s * (out + .022), .012, .175, r - .012), (s * (out + .024), .012, .135, r - .030)], .05)
            x = s * out
            for z, k in ((.205, 1), (.168, -1)):    # cloth stacking at the ankle
                leg = leg + crease(p, [(x - .07, z + .012 * k), (x + .02, z - .010 * k), (x + .10, z + .016 * k)], .011, .010)
            leg = leg + crease(p, [(x - s * .055, .545), (x + s * .010, .520), (x + s * .055, .530)], .012, .008) \
                + crease(p, [(x - s * .050, .462), (x + s * .020, .440), (x + s * .062, .462)], .012, .008) \
                + crease(p, [(x + s * .058, .70), (x + s * .040, .60), (x + s * .058, .42)], .012, .006)
            d = join(d, leg, .012 + .060 * np.clip((p.z - .76) / .08, 0, 1) * np.clip((.94 - p.z) / .06, 0, 1))
        return d
    parts["sweats"] = ("sweats", (-.27, -.17, .10), (.27, .17, 1.03), sweats)
    for s in (-1, 1):
        ax = s * (foot[s] + .024)
        parts[f"cuff{s}"] = ("sweats_rib", (ax - .08, -.08, .06), (ax + .08, .10, .16), lambda p, ax=ax: ribs(p, ax, .012, cap(p, (ax, .012, .098), (ax, .012, .135), .043, .047)))
        t = s * (.014 if s < 0 else .034)
        parts[f"shoe{s}"] = ("shoe", (ax - .10, -.22, .02), (ax + .10, .12, .15), lambda p, ax=ax, t=t: np.maximum(join(
            join(ell(p, (ax + t, -.090, .046), (.045, .088, .040)), ell(p, (ax, .030, .066), (.040, .060, .052)), .05), cap(p, (ax, .006, .08), (ax, .012, .118), .040, .043), .025), .028 - p.z))
        parts[f"sole{s}"] = ("sole", (ax - .10, -.22, -.01), (ax + .10, .12, .06), lambda p, ax=ax, t=t: both(join(
            ell(p, (ax + t, -.086, .024), (.050, .100, .050)), ell(p, (ax, .030, .024), (.045, .070, .050)), .05), abs(p.z - .017) - .017, .008))
        parts[f"tongue{s}"] = ("sole", (ax - .06, -.14, .05), (ax + .06, .0, .15), lambda p, ax=ax, t=t: path(p, [(ax + t * .7, -.108, .080, .017), (ax + t * .3, -.050, .112, .020)], .01, .8))


def ribs(p, cx, cy, d):
    return d + .0012 * np.sin(np.arctan2(p.y - cy, p.x - cx) * 40)


def hoodie(parts, b, _):
    def base(p):
        return upper(p, b, .022, .965)

    def body(p):
        d = base(p)
        d = d - .012 * np.exp(-((p.z - 1.000) / .030) ** 2)            # cloth resting on the hem
        c, w = b["chest"], b["waist"]
        for s in (-1, 1):
            arm = path(p, arm_points(b, s, .020), .05)
            wx, _, wz, _ = arm_points(b, s)[2]
            ex, _, ez, _ = arm_points(b, s)[1]
            arm = arm - .010 * np.exp(-((p.z - wz - .050) / .030) ** 2)
            for z in (.080, .115):                                          # sleeve bunching
                arm = arm + crease(p, [(wx - .06, wz + z + s * .012), (wx, wz + z - .008), (wx + .06, wz + z - s * .012)], .010, .009)
            arm = arm + crease(p, [(ex - s * .055, ez + .030), (ex, ez + .010), (ex + s * .03, ez + .020)], .011, .010) \
                + crease(p, [(ex - s * .055, ez + .004), (ex - s * .01, ez - .030), (ex + s * .03, ez - .035)], .011, .009)
            d = join(d, arm, np.where(p.z > 1.33, .060, .016))
            d = d + crease(p, [(s * (c + .020), 1.330), (s * (c - .040), 1.290), (s * (c - .090), 1.285)], .013, .010) \
                + crease(p, [(s * (c + .020), 1.300), (s * (c - .020), 1.235), (s * (c - .060), 1.200)], .012, .009) \
                + crease(p, [(s * (w + .035), 1.075), (s * (w - .025), 1.045), (s * (w - .070), 1.050)], .011, .009)
        return cut(d, cap(p, (0, -.030, 1.46), (0, -.055, 1.58), .062, .110), .008)
    parts["hoodie"] = ("top", (-.36, -.2, .90), (.36, .2, 1.56), body)

    def pocket(p):
        shell = abs(base(p)) - .012
        w = .118 - np.clip((p.z - 1.060) / .10, 0, 1) * .050
        return np.maximum(both(shell, np.maximum(abs(p.x) - w, np.maximum(1.022 - p.z, p.z - 1.158)), .006), p.y)
    parts["pocket"] = ("top", (-.17, -.2, .99), (.17, .0, 1.19), pocket)
    parts["hem"] = ("top_rib", (-.23, -.17, .92), (.23, .17, 1.00), lambda p: ribs(p, 0, 0, both(
        torso(p, [(.930, b["hip"] + .016, .112, .003), (.990, b["hip"] + .020, .114, .003)]), abs(p.z - .960) - .027, .008)))
    for s in (-1, 1):
        wx, wy, wz, _ = arm_points(b, s)[2]
        parts[f"sleeve{s}"] = ("top_rib", (wx - .07, wy - .07, wz - .03), (wx + .07, wy + .07, wz + .07),
                               lambda p, wx=wx, wy=wy, wz=wz: ribs(p, wx, wy, cap(p, (wx, wy, wz + .004), (wx - .002, wy + .005, wz + .030), b["arm"] - .007, b["arm"] - .002)))

    def hood(p):
        d = join(ring(p, (0, .034, 1.476), .092, .086, .026, .62, 1.3), ell(p, (0, .118, 1.480), (.100, .050, .080)), .035)
        d = cut(d, ell(p, (0, .056, 1.565), (.072, .064, .055)), .010)
        for s in (-1, 1):
            d = join(d, path(p, [(s * .082, -.022, 1.452, .021), (s * .044, -.084, 1.412, .017), (s * .006, -.108, 1.372, .011)], .01), .012)
        return d
    parts["hood"] = ("top", (-.17, -.16, 1.33), (.17, .21, 1.62), hood)

    def front(x, z):
        ray = P((x, -.22, z), (x, 0, z), .0005)
        return float(ray.y[0, np.argmax(body(ray)[0, :, 0] < 0), 0]) - .004
    for s in (-1, 1):
        x = s * .030
        line = [(x + s * .004 * i, front(x + s * .004 * i, z), z, .0042) for i, z in enumerate((1.375, 1.31, 1.245))]
        parts[f"string{s}"] = ("sole", (x - .03, -.2, 1.20), (x + .03, -.05, 1.40), lambda p, line=line: join(path(p, line, .004), cap(p, line[-1][:3], (line[-1][0], line[-1][1], 1.222), .0062, .0062), .003))


def shirt(parts, b, top):
    long, tank = top == "longsleeve", top == "tank"

    def body(p):
        d = upper(p, b, .017, .925)
        c, w = b["chest"], b["waist"]
        for s in (-1, 1):
            if tank:
                d = cut(d, ell(p, (s * (c + .040), .0, 1.395), (.078, .20, .120)), .006)
            else:
                a = arm_points(b, s, .012)
                if long:
                    arm = path(p, a, .04)
                    wx, wz, ex, ez = a[2][0], a[2][2], a[1][0], a[1][2]
                    for z in (.050, .080, .112):
                        arm = arm + crease(p, [(wx - .06, wz + z + s * .010), (wx, wz + z - .008), (wx + .06, wz + z - s * .010)], .009, .007)
                    arm = arm + crease(p, [(ex - s * .055, ez + .020), (ex, ez), (ex + s * .03, ez + .010)], .010, .008)
                else:
                    (x0, y0, z0, r0), (x1, y1, z1, _) = a[:2]
                    t = .60
                    end = (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, z0 + (z1 - z0) * t)
                    arm = both(path(p, [a[0], (x0 + (x1 - x0) * .9, y0, z0 + (z1 - z0) * .9, r0 + .012)], .04), end[2] + (p.x - end[0]) * s * .30 - p.z, .004)
                d = join(d, arm, np.where(p.z > 1.33, .050, .012))
            d = d + crease(p, [(s * (c + .010), 1.320), (s * (c - .040), 1.285), (s * (c - .085), 1.280)], .012, .008) \
                + crease(p, [(s * (w + .030), 1.130), (s * (w - .030), 1.095), (s * (w - .075), 1.100)], .011, .008) \
                + crease(p, [(s * (w + .035), 1.040), (s * (w - .035), 1.000), (s * (w - .080), 1.010)], .011, .005)
        if tank:
            return cut(d, ell(p, (0, -.10, 1.500), (.080, .11, .090)), .006)
        return cut(d, cap(p, (0, -.030, 1.492), (0, -.055, 1.58), .062, .105), .006)
    parts["shirt"] = ("top", (-.36, -.2, .90), (.36, .2, 1.56), body)
    if top == "tee":
        parts["band"] = ("accent", (-.24, -.2, 1.24), (.24, .2, 1.33), lambda p: np.maximum(both(body(p) - .0035, abs(p.z - 1.285) - .024, .002), abs(p.x) - b["chest"] - .024))
    if not long:
        def bare(p):
            d = path(p, arm_points(b, -1), .05)
            d = np.minimum(d, path(p, arm_points(b, 1), .05))
            if tank:
                d = join(d, both(upper(p, b, -.004), 1.30 - p.z, .01), .05)
            return d
        parts["arms"] = ("skin", (-.34, -.16, .92), (.34, .16, 1.54), bare)
