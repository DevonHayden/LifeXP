"""The first animal: a small sitting wolf."""
import numpy as np
from shapes import *

HZ = .74


def wolf():
    parts = {}

    def body(p):
        d = path(p, [(0, .16, .20, .150), (0, .08, .36, .140), (0, -.01, .50, .118), (0, -.05, .62, .100)], .06)
        for s in (-1, 1):
            d = join(d, ell(p, (s * .125, .10, .150), (.082, .150, .130)), .045)   # haunches
            d = join(d, path(p, [(s * .070, -.055, .42, .060), (s * .076, -.088, .22, .044), (s * .078, -.092, .07, .042)], .04), .035)
        for i in range(12):   # a shaggy ruff around the neck
            a = i * np.pi / 6
            x, y = np.sin(a), np.cos(a)
            d = join(d, path(p, [(x * .080, -.045 + y * .080, .625, .050), (x * .122, -.040 + y * .118, .545, .036), (x * .136, -.034 + y * .130, .485, .008)], .02), .018)
        return np.maximum(d + .0016 * np.sin(p.z * 70 + 6 * np.sin(p.x * 25)) * np.sin(p.x * 60), .012 - p.z)
    parts["body"] = ("fur", (-.26, -.24, 0), (.26, .36, .76), body)

    def chest(p):
        d = path(p, [(0, -.128, .60, .064), (0, -.142, .50, .068), (0, -.082, .33, .066)], .05)
        return d + .004 * np.sin(p.x * 80 + p.z * 10) * np.clip((.5 - p.z) * 6, 0, 1)
    parts["chest"] = ("fur_light", (-.14, -.24, .22), (.14, .06, .72), chest)

    for s in (-1, 1):
        def paw(p, s=s):
            d = ell(p, (s * .080, -.125, .036), (.052, .074, .042))
            for t in (-1, 1):
                d = cut(d, cap(p, (s * .080 + t * .016, -.205, .060), (s * .080 + t * .014, -.165, .066), .005, .003), .008)
            return np.maximum(d, .002 - p.z)
        parts[f"paw{s}"] = ("fur_light", (s * .08 - .09, -.23, -.01), (s * .08 + .09, -.02, .12), paw)
        parts[f"hind{s}"] = ("fur_light", (s * .16 - .09, -.14, -.01), (s * .16 + .09, .10, .11),
                             lambda p, s=s: np.maximum(ell(p, (s * .160, -.030, .034), (.050, .085, .040)), .002 - p.z))

    def head(p):
        d = ell(p, (0, -.050, HZ), (.158, .145, .140))
        d = join(d, ell(p, (0, -.110, HZ - .045), (.118, .085, .078)), .05)
        for s in (-1, 1):
            for z, l in ((-.045, .052), (-.085, .040)):
                d = join(d, path(p, [(s * .110, -.030, HZ + z + .02, .050), (s * (.140 + l), -.012, HZ + z - .03, .006)], .01), .022)
        return join(d, cap(p, (0, -.04, .60), (0, -.04, .70), .105, .11), .05)
    parts["head"] = ("fur", (-.24, -.24, .52), (.24, .14, .92), head)

    def mask(p):   # pale cheeks and muzzle, just proud of the head
        m = join(ell(p, (0, -.170, HZ - .056), (.062, .090, .048)), ell(p, (0, -.232, HZ - .058), (.044, .062, .038)), .04)
        for s in (-1, 1):
            cheek = both(head(p) - .0025, ell(p, (s * .092, -.140, HZ - .064), (.080, .11, .056)), .006)
            m = join(m, cheek, .022)
        chin = ell(p, (0, -.205, HZ - .094), (.036, .062, .022))
        return join(m, chin, .012)
    parts["mask"] = ("fur_light", (-.19, -.36, HZ - .16), (.19, -.02, HZ + .05), mask)

    parts["nose"] = ("nose", (-.05, -.35, HZ - .08), (.05, -.24, HZ + .01), lambda p: join(ell(p, (0, -.292, HZ - .036), (.024, .017, .016)), ell(p, (0, -.292, HZ - .047), (.012, .014, .013)), .01))
    for s in (-1, 1):   # the mouth line, laid on the surface of the muzzle
        def side(y, z):
            ray = P((0, y, z), (.16, y, z), .0004)
            return float(ray.x[np.argmax(mask(ray)[:, 0, 0] > 0), 0, 0])
        line = [(s * side(y, z), y, z, r) for y, z, r in [(y, HZ - .082 + .0045 * ((y + .215) / .045) ** 2, .0042) for y in np.linspace(-.262, -.168, 12)]]
        parts[f"smile{s}"] = ("nose", (-.10, -.32, HZ - .12), (.10, -.1, HZ - .04), lambda p, line=line: path(p, line, .002))

    for s in (-1, 1):
        parts[f"eye{s}"] = ("iris", (s * .062 - .03, -.22, HZ - .02), (s * .062 + .03, -.12, HZ + .05), lambda p, s=s: ell(p, (s * .062, -.176, HZ + .016), (.0205, .014, .0215)))
        parts[f"pupil{s}"] = ("eye", (s * .062 - .03, -.22, HZ - .02), (s * .062 + .03, -.12, HZ + .05), lambda p, s=s: ell(p, (s * .061, -.1835, HZ + .016), (.0125, .0095, .0145)))
        parts[f"glint{s}"] = ("glint", (s * .062 - .02, -.21, HZ + .01), (s * .062 + .02, -.17, HZ + .04), lambda p, s=s: ell(p, (s * .062 - .005, -.1925, HZ + .022), (.0045, .003, .005)))
        parts[f"brow{s}"] = ("fur_light", (s * .05 - .04, -.22, HZ + .03), (s * .05 + .04, -.10, HZ + .10), lambda p, s=s: both(head(p) - .003, ell(p, (s * .052, -.165, HZ + .064), (.021, .06, .012)), .005))

        def ear(p, s=s):
            return path(p, [(s * .092, -.035, HZ + .085, .058), (s * .120, -.040, HZ + .160, .036), (s * .132, -.046, HZ + .212, .012)], .02, 1)
        parts[f"tip{s}"] = ("fur_dark", (s * .11 - .09, -.13, HZ + .10), (s * .11 + .09, .06, HZ + .27), lambda p, s=s: both(ear(p, s) - .002, HZ + .172 - p.z, .004))
        parts[f"ear{s}"] = ("fur", (s * .11 - .09, -.13, HZ + .02), (s * .11 + .09, .06, HZ + .25), lambda p, s=s: cut(ear(p, s), ell(p, (s * .114, -.098, HZ + .135), (.026, .034, .058)), .008))
        parts[f"inner{s}"] = ("fur_light", (s * .11 - .09, -.13, HZ + .02), (s * .11 + .09, .06, HZ + .25), lambda p, s=s: both(ear(p, s) + .004, ell(p, (s * .114, -.088, HZ + .130), (.026, .042, .058)), .003))

    def tail(p):
        t = np.linspace(0, 1, 9)
        pts = [(.10 + .30 * a, .26 - .10 * a - .10 * a * a, .085 + .10 * a * a, .038 + .052 * np.sin(np.pi * min(a * .92, 1)) ** 1.2) for a in t]
        return path(p, pts, .03) + .004 * np.sin(p.x * 60 + p.z * 40) * np.sin(p.y * 50)
    parts["tail"] = ("fur", (-.05, -.12, .0), (.54, .40, .36), tail)
    parts["tail_tip"] = ("fur_dark", (.30, -.12, .0), (.54, .40, .36), lambda p: both(tail(p) - .002, .345 - p.x + .012 * np.sin(p.z * 90), .004))

    return parts
