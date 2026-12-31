"""Draws every background as an SVG, a picture made of shapes that stays sharp at any size.

    python backgrounds/draw.py

Each scene is 600 wide and 900 tall. The character stands in the middle with their
feet near y = 760, so landmarks go to the left and right. All of it is our own art:
the story scenes borrow a mood, never a place, a character or a logo from a film,
show or game.
"""

import math
import random
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / "web" / "src" / "backgrounds"
WIDTH, HEIGHT = 600, 900


class Scene:
    def __init__(self, seed: int = 1) -> None:
        self.random = random.Random(seed)
        self.parts: list[str] = []
        self.fills = 0

    def gradient(self, *stops: tuple[float, str], radial: tuple[float, float, float] | None = None) -> str:
        self.fills += 1
        marks = "".join(
            f'<stop offset="{at}" stop-color="{color[:7]}"' + (f' stop-opacity="{int(color[7:], 16) / 255:.2f}"' if len(color) > 7 else "") + "/>"
            for at, color in stops
        )
        if radial:
            x, y, r = radial
            tag = f'<radialGradient id="g{self.fills}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{r}">{marks}</radialGradient>'
        else:
            tag = f'<linearGradient id="g{self.fills}" x2="0" y2="1">{marks}</linearGradient>'
        self.parts.append(tag)
        return f"url(#g{self.fills})"

    def add(self, tag: str, **attributes) -> None:
        written = " ".join(f'{name.replace("_", "-")}="{round(value, 1) if isinstance(value, float) else value}"' for name, value in attributes.items())
        self.parts.append(f"<{tag} {written}/>")

    def rect(self, x, y, w, h, fill, **more):
        self.add("rect", x=x, y=y, width=w, height=h, fill=fill, **more)

    def circle(self, x, y, r, fill, **more):
        self.add("circle", cx=x, cy=y, r=r, fill=fill, **more)

    def shape(self, points, fill, **more):
        self.add("path", d="M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in points) + "z", fill=fill, **more)

    def path(self, d, fill="none", **more):
        self.add("path", d=d, fill=fill, **more)

    def sky(self, *stops):
        self.rect(0, 0, WIDTH, HEIGHT, self.gradient(*stops))

    def glow(self, x, y, r, color, strength="cc"):
        self.rect(0, 0, WIDTH, HEIGHT, self.gradient((0, color + strength), (1, color + "00"), radial=(x, y, r)))

    def stars(self, count, bottom, color="#ffffff"):
        for _ in range(count):
            self.circle(self.random.randint(0, WIDTH), self.random.randint(0, bottom), self.random.choice((1, 1, 1.5, 2)), color, opacity=self.random.choice((.4, .6, .9)))

    def windows(self, x, y, w, h, color, chance=.45, step=(13, 17), size=(5, 7)):
        """Lit windows as one path, to keep the file small."""
        d = ""
        for column in range(int((w - 8) // step[0])):
            for row in range(int((h - 10) // step[1])):
                if self.random.random() < chance:
                    d += f"M{x + 7 + column * step[0]:.0f} {y + 10 + row * step[1]:.0f}h{size[0]}v{size[1]}h-{size[0]}z"
        if d:
            self.path(d, color)

    def skyline(self, base, low, high, fill, lit=None, chance=.3, width=(34, 70)):
        x = -10
        while x < WIDTH:
            w, h = self.random.randint(*width), self.random.randint(low, high)
            self.rect(x, base - h, w + 1, h, fill)
            if lit:
                self.windows(x, base - h, w, h, lit, chance)
            x += w

    def water(self, top, dark, shine):
        self.rect(0, top, WIDTH, HEIGHT - top, dark)
        for _ in range(46):
            y = self.random.randint(top + 6, HEIGHT)
            w = self.random.randint(16, 40 + (y - top) // 3)
            self.rect(self.random.randint(-20, WIDTH), y, w, 3, shine, rx=1.5, opacity=self.random.choice((.18, .3, .45)))

    def promenade(self, stone, edge, line):
        """A stone walkway along the water, for the character to stand on."""
        self.rect(0, 742, WIDTH, HEIGHT - 742, stone)
        self.rect(0, 742, WIDTH, 10, edge)
        self.path("M0 800H600M0 868H600" + "".join(f"M{300 + step * 70} 752L{300 + step * 120} 900" for step in range(-5, 6)), stroke=line, stroke_width=2.5)

    def save(self, name):
        text = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" preserveAspectRatio="xMidYMid slice">{"".join(self.parts)}</svg>\n'
        (OUTPUT / f"{name}.svg").write_text(text)


def basic(name, top, bottom, light):
    s = Scene()
    s.sky((0, top), (1, bottom))
    s.glow(300, 560, 430, light, "ff")
    s.save(name)


def philadelphia():
    s = Scene(4)
    s.sky((0, "#2b2358"), (.4, "#8a4a86"), (.62, "#f08a6b"), (.75, "#ffd29a"))
    s.glow(300, 640, 330, "#ffdf9e")
    s.skyline(690, 90, 200, "#8b5480")
    s.skyline(690, 60, 150, "#5d3a6b", "#ffcf8a", .15)
    # Two glass towers with pointed crowns
    for x, w, top in ((408, 74, 300), (494, 66, 360)):
        s.rect(x, top, w, 690 - top, "#3b2c5a")
        s.windows(x, top, w, 690 - top, "#ffd58f", .4)
        s.shape([(x, top), (x + w / 2, top - 74), (x + w, top)], "#4a3870")
        s.shape([(x + 12, top), (x + w / 2, top - 46), (x + w - 12, top)], "#6c5594")
        s.rect(x + w / 2 - 2, top - 120, 4, 50, "#4a3870")
    # The clock tower of City Hall, with its statue on top
    s.rect(0, 560, 220, 130, "#47324f")
    for x in range(8, 215, 26):
        s.path(f"M{x} 640v-30a8 8 0 0 1 16 0v30z", "#ffcf8a", opacity=.75)
    s.shape([(0, 560), (14, 528), (206, 528), (220, 560)], "#33253f")
    s.rect(72, 330, 76, 230, "#553c5c")
    s.rect(64, 420, 92, 10, "#6d4f72")
    s.rect(64, 330, 92, 12, "#6d4f72")
    s.circle(110, 380, 24, "#33253f")
    s.circle(110, 380, 19, "#ffe9b8")
    s.path("M110 380V366M110 380l9 6", stroke="#33253f", stroke_width=3)
    for x in (84, 104, 124):
        s.path(f"M{x} 520v-60a6 6 0 0 1 12 0v60z", "#33253f")
    s.path("M74 330Q78 262 110 236Q142 262 146 330z", "#3d2d49")
    s.rect(100, 214, 20, 26, "#553c5c")
    s.path("M104 214q-3-22 3-30h6q6 8 3 30z", "#33253f")
    s.circle(110, 178, 6, "#33253f")
    s.path("M101 178h18", stroke="#33253f", stroke_width=3)
    s.water(690, "#3a2650", "#ffb37d")
    s.promenade("#5a4160", "#8d6a86", "#47324f")
    s.save("philadelphia")


def new_york():
    s = Scene(9)
    s.sky((0, "#060b1f"), (.5, "#14295a"), (.8, "#3a5fa0"))
    s.stars(70, 420)
    s.circle(330, 110, 40, "#f4f0da")
    s.glow(330, 110, 170, "#cfdcff", "66")
    s.skyline(700, 150, 290, "#1b3163", "#ffdf8a", .16)
    # A stepped tower with a mast, lit from below
    for x, w, top in ((44, 128, 520), (60, 96, 400), (74, 68, 300), (88, 40, 268), (98, 20, 240)):
        s.rect(x, top, w, 700 - top, "#0f1f45")
        s.windows(x, top, w, 700 - top, "#ffdf8a", .28)
    s.rect(106, 150, 4, 92, "#0f1f45")
    s.rect(88, 268, 40, 8, "#7fb6ff")
    s.rect(74, 300, 68, 6, "#7fb6ff")
    s.circle(108, 150, 4, "#ff6b6b")
    # An art deco crown of arches
    s.rect(436, 380, 84, 320, "#13244e")
    s.windows(436, 390, 84, 310, "#ffdf8a", .35)
    for step, color in enumerate(("#2a4684", "#4f74b8", "#2a4684", "#4f74b8")):
        w, h = 84 - step * 20, 380 - step * 34
        s.path(f"M{478 - w / 2} {h}q0-{w * .75} {w / 2}-{w * .95}q{w / 2} {w * .2} {w / 2} {w * .95}z", color)
    s.path("M474 226L478 140L482 226z", "#4f74b8")
    s.skyline(700, 40, 120, "#0a1531", "#ffdf8a", .3)
    s.water(700, "#0a1634", "#7fa9ee")
    s.promenade("#1c2a4c", "#3d5487", "#14203d")
    s.save("new-york")


def tokyo():
    s = Scene(5)
    s.sky((0, "#5f8fd0"), (.4, "#f3b6c6"), (.66, "#ffe3cf"))
    s.circle(180, 290, 86, "#ff6a5e")
    s.shape([(20, 660), (238, 320), (268, 330), (300, 318), (332, 332), (360, 322), (590, 660)], "#5b6fa6")
    s.shape([(168, 430), (238, 320), (268, 330), (300, 318), (332, 332), (360, 322), (434, 430), (398, 412), (372, 446), (340, 408), (306, 450), (272, 410), (240, 446), (208, 412)], "#ffffff")
    s.path("M0 610Q150 560 300 610T600 590V720H0z", "#7f9ac0")
    s.path("M0 660Q160 610 320 655T600 640V740H0z", "#4d6d8c")
    # A pagoda with five curved roofs
    for level in range(5):
        y, w = 650 - level * 62, 150 - level * 17
        s.rect(484 - w * .29, y - 34, w * .58, 40, "#b5413e")
        s.rect(484 - w * .2, y - 26, w * .4, 22, "#ffd58a")
        s.path(f"M{484 - w * .29} {y - 26}v24M{484} {y - 26}v24M{484 + w * .29} {y - 26}v24", stroke="#7d2a30", stroke_width=4)
        s.path(f"M{484 - w / 2 - 10} {y - 30}Q{484 - w * .3} {y - 38} {484 - w * .26} {y - 62}H{484 + w * .26}Q{484 + w * .3} {y - 38} {484 + w / 2 + 10} {y - 30}z", "#33304a")
    s.path("M484 342V270", stroke="#33304a", stroke_width=5)
    s.path("M476 300h16M478 288h12M480 276h8", stroke="#33304a", stroke_width=3)
    s.rect(0, 690, 600, 210, s.gradient((0, "#6d8f74"), (1, "#3f5c56")))
    s.path("M210 900Q260 760 292 690H318Q350 760 400 900z", "#d9c6ad")
    # Cherry blossom in the corner, and loose petals
    s.path("M-10 60Q90 90 150 150T250 190M70 88Q100 60 150 62M120 122Q110 170 130 210", stroke="#5b3b3f", stroke_width=9, stroke_linecap="round")
    for _ in range(80):
        t = s.random.random()
        x, y = -10 + 260 * t + s.random.gauss(0, 24), 60 + 120 * t + s.random.gauss(0, 28)
        s.circle(x, y, s.random.randint(9, 18), s.random.choice(("#ffc4d6", "#ff9fbd", "#ffe0ea")))
    for _ in range(30):
        x, y = s.random.randint(0, 600), s.random.randint(180, 880)
        s.add("ellipse", cx=x, cy=y, rx=6, ry=3, fill="#ffc4d6", transform=f"rotate({s.random.randint(0, 180)} {x} {y})")
    s.save("tokyo")


def paris():
    s = Scene(6)
    s.sky((0, "#3d4f8f"), (.35, "#b981b4"), (.6, "#ffb59a"), (.76, "#ffe0b0"))
    for x, y, w in ((90, 170, 150), (330, 110, 190), (40, 330, 120), (250, 270, 130)):
        s.path(f"M{x} {y}h{w}a14 14 0 0 0-26-16a26 26 0 0 0-46-8a22 22 0 0 0-40 8a14 14 0 0 0-{w - 96} 16z", "#ffd3c4", opacity=.55)
    s.skyline(690, 50, 95, "#a4718f", "#ffe2a6", .18, (40, 80))
    # The iron tower: four legs, two decks and a lattice
    iron, light = "#4b3350", "#8b5f73"
    s.path("M352 700Q424 560 444 330L454 150H466L476 330Q496 560 568 700H520Q500 610 460 610T400 700z", iron)
    s.path("M424 560Q446 480 452 380H468Q474 480 496 560z", "#e79f9a")
    s.path("M452 340L456 220H464L468 340z", light)
    for y, w in ((566, 150), (376, 62), (196, 24)):
        s.rect(460 - w / 2, y, w, 13, iron)
        s.rect(460 - w / 2, y, w, 4, light)
    for y in range(590, 690, 24):
        half = 58 + (y - 566) * .33
        s.path(f"M{460 - half - 12:.0f} {y + 20}l26-20M{460 - half - 4:.0f} {y}l12 22M{460 + half + 12:.0f} {y + 20}l-26-20M{460 + half + 4:.0f} {y}l-12 22", stroke=light, stroke_width=3)
    for y in range(396, 556, 20):
        s.path(f"M{446 - (y - 396) * .12:.0f} {y}l-5 18M{474 + (y - 396) * .12:.0f} {y}l5 18", stroke=light, stroke_width=3)
    s.path("M460 150V112", stroke=iron, stroke_width=4)
    s.rect(0, 690, 600, 210, s.gradient((0, "#6f8a62"), (1, "#3f5a4c")))
    s.path("M170 900Q250 760 286 690H324Q360 760 440 900z", "#efd2ae")
    for side in (0, 1):
        for step in range(5):
            x, y, r = 210 - step * 52, 690 + step * 22, 26 + step * 9
            x = 600 - x if side else x
            s.rect(x - 3, y, 6, r, "#4a3a3c")
            s.circle(x, y - r * .5, r, "#3f6350")
            s.circle(x - r * .25, y - r * .75, r * .55, "#5d8264")
    s.save("paris")


def giza():
    s = Scene(7)
    s.sky((0, "#2f7fc0"), (.45, "#ffd08a"), (.7, "#ffe9bd"))
    s.circle(160, 210, 50, "#fff6d8")
    s.glow(160, 210, 240, "#fff1c0", "aa")
    for x, top, half, base in ((470, 400, 210, 660), (120, 330, 260, 690)):
        s.shape([(x - half, base), (x, top), (x + half * .35, base)], "#e3ae66")
        s.shape([(x, top), (x + half * .35, base), (x + half, base)], "#a96f3e")
        for row in range(1, 9):
            y = top + (base - top) * row / 9
            part = row / 9
            s.path(f"M{x - half * part:.0f} {y:.0f}H{x + half * .35 * part:.0f}", stroke="#c9914f", stroke_width=2)
            s.path(f"M{x + half * .35 * part:.0f} {y:.0f}H{x + half * part:.0f}", stroke="#8f5b34", stroke_width=2)
    s.path("M0 680Q140 630 300 680T600 660V900H0z", "#e0a860")
    s.path("M0 740Q200 690 360 740T600 725V900H0z", "#cf9150")
    s.path("M0 820Q180 770 340 815T600 800V900H0z", "#b97a42")
    for x, y, h in ((520, 745, 150), (562, 760, 115), (44, 770, 120)):
        s.path(f"M{x} {y}Q{x + 12} {y - h / 2} {x + 4} {y - h}", stroke="#6b4530", stroke_width=9, stroke_linecap="round")
        for turn in (-160, -130, -95, -60, -25, 10, 170):
            a = math.radians(turn)
            ex, ey = x + 4 + 52 * math.cos(a), y - h + 40 * math.sin(a) + 20
            s.path(f"M{x + 4} {y - h}Q{(x + 4 + ex) / 2:.0f} {min(y - h, ey) - 14:.0f} {ex:.0f} {ey:.0f}Q{(x + 4 + ex) / 2:.0f} {min(y - h, ey) + 4:.0f} {x + 4} {y - h}z", "#3f6b45")
    s.save("giza")


def center_court():
    s = Scene(8)
    s.sky((0, "#0b0e1c"), (.7, "#27305a"))
    # The crowd, row by row
    for row in range(17):
        y = 250 + row * 24
        s.rect(0, y, 600, 24, "#161b38" if row % 2 else "#1b2145")
        for x in range(-6 + (row % 2) * 9, 610, 18):
            color = s.random.choice(("#33406f", "#3c4a80", "#2b365f", "#5a4a78", "#7d4a5c", "#41618f"))
            s.circle(x + s.random.randint(-2, 2), y + 9, 6, color)
            s.rect(x - 8, y + 14, 16, 12, color, rx=5)
    for _ in range(14):
        s.circle(s.random.randint(0, 600), s.random.randint(260, 620), 3, "#ffffff")
    # Lights in the roof
    s.path("M0 120H600M0 160H600M40 120l40 40 40-40 40 40 40-40 40 40 40-40 40 40 40-40 40 40 40-40 40 40 40-40", stroke="#2c3560", stroke_width=5)
    for x in (70, 210, 390, 530):
        s.shape([(x - 20, 178), (x + 20, 178), (300 + (x - 300) * .7 + 130, 720), (300 + (x - 300) * .7 - 130, 720)], s.gradient((0, "#dfe9ff55"), (1, "#dfe9ff00")))
        s.rect(x - 26, 160, 52, 18, "#eef4ff", rx=4)
    s.rect(0, 640, 600, 34, "#ff7a3c")
    s.rect(0, 640, 600, 5, "#ffb27d")
    # The floor
    s.rect(0, 674, 600, 226, s.gradient((0, "#c98548"), (1, "#8d5228")))
    for x in range(-900, 1501, 75):
        s.path(f"M{300 + (x - 300) * .45:.0f} 674L{x} 900", stroke="#7a4522", stroke_width=2, opacity=.5)
    s.path("M-40 900Q60 730 300 730T640 900M190 674L120 900M410 674L480 900", stroke="#fff3df", stroke_width=6)
    # The hoop
    s.path("M560 690V380Q560 340 520 340H500", stroke="#39426f", stroke_width=16)
    s.rect(396, 270, 128, 92, "#f4f8ff", rx=5, opacity=.92)
    s.rect(396, 270, 128, 92, "none", rx=5, stroke="#ff7a3c", stroke_width=5)
    s.rect(436, 312, 48, 34, "none", stroke="#ff7a3c", stroke_width=4)
    s.path("M432 366L444 420M446 368L452 422M460 368V424M474 368L468 422M488 366L476 420M436 384H484M440 402H480", stroke="#ffffff", stroke_width=2.5)
    s.add("ellipse", cx=460, cy=364, rx=31, ry=7, fill="none", stroke="#ff5a2a", stroke_width=6)
    s.save("center-court")


def final_form():
    s = Scene(12)
    s.sky((0, "#12305c"), (.45, "#2e7fa6"), (.72, "#f6cf7a"))
    for x, y, w in ((-60, 150, 300), (320, 90, 340), (380, 260, 260), (-80, 330, 220)):
        s.path(f"M{x} {y}Q{x + w * .2} {y - 46} {x + w * .45} {y - 22}T{x + w} {y}Q{x + w * .6} {y + 26} {x} {y}z", "#0e2547", opacity=.55)
    # Rock towers
    for x, w, top, dark, lit in ((40, 92, 420, "#7a4a35", "#b8734a"), (150, 60, 520, "#8a563c", "#c98556"), (470, 70, 490, "#8a563c", "#c98556"), (560, 100, 380, "#7a4a35", "#b8734a")):
        s.path(f"M{x - w / 2 - 14} 720L{x - w / 2 + 4} {top + 60}L{x - w / 2 - 6} {top + 20}L{x - w * .2} {top}H{x + w * .3}L{x + w / 2} {top + 26}L{x + w / 2 - 8} {top + 90}L{x + w / 2 + 16} 720z", dark)
        s.path(f"M{x - w / 2 - 14} 720L{x - w / 2 + 4} {top + 60}L{x - w / 2 - 6} {top + 20}L{x - w * .2} {top}H{x - 4}L{x - 14} {top + 80}L{x} 720z", lit)
        s.path(f"M{x - w / 2} {top + 70}H{x + w / 2 - 8}M{x - w / 2} {top + 130}H{x + w / 2 - 4}", stroke="#5c3628", stroke_width=4, opacity=.6)
    s.path("M0 700Q150 670 300 700T600 690V900H0z", "#b06a42")
    s.path("M0 770Q160 740 300 772T600 760V900H0z", "#8b4f35")
    # The surge of energy, rising from the feet
    s.glow(300, 520, 330, "#fff2a0", "dd")
    for scale, color, opacity in ((1.1, "#ffc83d", .35), (.9, "#ffe46b", .45), (.68, "#fffbd0", .6)):
        points = []
        for step in range(-8, 9):
            x = 300 + step * 24 * scale
            edge = 780 - 590 * scale * (1 - (abs(step) / 8.6) ** 2) ** .55
            points += [(x, edge + (0 if step % 2 else 84 * scale))]
        top = "L".join(f"{x:.0f} {y:.0f}" for x, y in points)
        s.path(f"M{300 - 150 * scale:.0f} 780L{top}L{300 + 150 * scale:.0f} 780Q300 {780 + 50 * scale:.0f} {300 - 150 * scale:.0f} 780z", color, opacity=opacity)
    s.add("ellipse", cx=300, cy=782, rx=210, ry=34, fill="#fff3b0", opacity=.45)
    for d in ("M120 250l34 60-22 4 40 74-18 2 26 60", "M492 210l-30 66 20 2-34 70 16 4-22 56"):
        s.path(d, stroke="#ffffff", stroke_width=5, stroke_linejoin="round")
    for _ in range(16):
        x, y, r = s.random.choice((s.random.randint(20, 190), s.random.randint(410, 580))), s.random.randint(380, 760), s.random.randint(6, 17)
        s.shape([(x - r, y), (x - r * .3, y - r), (x + r, y - r * .4), (x + r * .6, y + r * .8), (x - r * .5, y + r * .7)], "#6b3f2e")
        s.shape([(x - r, y), (x - r * .3, y - r), (x + r, y - r * .4), (x, y)], "#d99a62")
    s.save("final-form")


def neon_district():
    s = Scene(3)
    s.sky((0, "#0a0620"), (.5, "#2b1055"), (.8, "#d6337c"))
    s.skyline(690, 240, 430, "#25104a", "#7de3ff", .1)
    s.glow(300, 640, 300, "#ff4fa3", "bb")
    signs = ("#ff3f96", "#33e6ff", "#ffe14d", "#9d6bff")
    for side in (0, 1):
        for depth, (edge, top) in enumerate(((196, 330), (138, 170), (76, 40))):
            x = 600 - edge if side else 0
            s.rect(x, top, edge, 740 - top, ("#1c0d3d", "#150a30", "#0d0620")[depth])
            s.windows(x, top, edge, 700 - top, ("#5c3fa8", "#3fa8c9", "#ff8ac2")[depth], .22, (17, 24), (9, 11))
        for number, (offset, y, w, h) in enumerate(((150, 400, 34, 130), (92, 250, 38, 170), (30, 420, 40, 150), (100, 560, 74, 34))):
            color = signs[(number + side * 2) % 4]
            x = 600 - offset - w if side else offset
            s.rect(x - 5, y - 5, w + 10, h + 10, color, rx=8, opacity=.22)
            s.rect(x, y, w, h, "#12072a", rx=5, stroke=color, stroke_width=4)
            # Made-up letters, so the signs say nothing
            for step in range(int(max(w, h) // 34)):
                cx, cy = (x + w / 2, y + 22 + step * 34) if h > w else (x + 20 + step * 34, y + h / 2)
                s.path(s.random.choice((f"M{cx - 8} {cy - 8}h16v16h-16zM{cx} {cy - 8}v16", f"M{cx - 9} {cy - 6}h18M{cx} {cy - 10}v20M{cx - 7} {cy + 8}l14-8", f"M{cx - 8} {cy + 9}V{cy - 9}h16v9h-16")), stroke=color, stroke_width=3)
    for y, x, w, color in ((210, 230, 60, "#33e6ff"), (150, 350, 44, "#ff3f96"), (290, 330, 30, "#ffe14d")):
        s.rect(x, y, w, 4, color, rx=2, opacity=.5)
        s.shape([(x + w, y - 5), (x + w + 24, y - 7), (x + w + 32, y + 3), (x + w, y + 7)], "#0d0620")
        s.circle(x + w + 30, y + 1, 3, "#ffffff")
    s.rect(0, 700, 600, 200, s.gradient((0, "#3d1457"), (1, "#0d0620")))
    for _ in range(60):
        y = s.random.randint(710, 895)
        s.rect(s.random.randint(-20, 590), y, s.random.randint(14, 70), 3, s.random.choice(signs), rx=1.5, opacity=s.random.choice((.25, .45, .7)))
    s.save("neon-district")


def retro_grid():
    s = Scene(2)
    s.sky((0, "#12063a"), (.45, "#5b1a80"), (.7, "#ff5fa2"))
    s.stars(80, 420)
    s.glow(300, 460, 330, "#ff7ab8", "99")
    s.circle(300, 440, 200, s.gradient((0, "#ffe46b"), (.55, "#ff8a5c"), (1, "#ff3f96")))
    for step in range(7):
        s.rect(90, 440 + step * 28, 420, 4 + step * 2.4, "#a93290")
    s.path("M0 640L50 560 96 604 160 500 214 588 250 560 300 640z", "#2a0d56")
    s.path("M300 640L356 566 396 596 452 486 520 592 560 548 600 600V640z", "#2a0d56")
    s.path("M0 640L50 560 96 604 160 500 214 588 250 560 300 640L356 566 396 596 452 486 520 592 560 548 600 600", stroke="#48e8ff", stroke_width=3)
    s.rect(0, 640, 600, 260, s.gradient((0, "#4a1277"), (1, "#14063a")))
    lines = "".join(f"M300 640L{300 + step * 130} 900" if abs(step) > 0 else "M300 640V900" for step in range(-14, 15))
    lines += "".join(f"M0 {640 + 260 * (step / 9) ** 2:.0f}H600" for step in range(10))
    s.path(lines, stroke="#ff5fd0", stroke_width=2.5, opacity=.85)
    s.save("retro-grid")


def night_watch():
    s = Scene(11)
    s.sky((0, "#070b16"), (.5, "#1d2b45"), (.85, "#55688a"))
    s.circle(410, 240, 118, "#e9edf2")
    for x, y, r in ((370, 210, 20), (440, 290, 26), (446, 190, 13), (386, 280, 11)):
        s.circle(x, y, r, "#cfd6e0")
    s.glow(410, 240, 320, "#b9cdf0", "55")
    s.shape([(60, 720), (84, 720), (260, 0), (120, 0)], s.gradient((0, "#fff3c400"), (1, "#fff3c466")))
    for x, y, w in ((-40, 140, 320), (300, 340, 340), (-60, 360, 240)):
        s.path(f"M{x} {y}Q{x + w * .25} {y - 40} {x + w * .5} {y - 14}T{x + w} {y}Q{x + w * .5} {y + 24} {x} {y}z", "#10192c", opacity=.7)
    s.skyline(720, 140, 280, "#1a263e", "#ffd98a", .12)
    s.skyline(720, 80, 200, "#111a2d", "#ffd98a", .2)
    # A water tank, standing on the next roof
    s.path("M462 700L476 580M560 700L546 580M470 640H552M476 580L552 640M546 580L470 640", stroke="#080d18", stroke_width=7)
    s.rect(458, 480, 106, 100, "#0c1322")
    s.path("M480 480v100M504 480v100M528 480v100", stroke="#1c2942", stroke_width=3)
    s.shape([(448, 482), (511, 432), (574, 482)], "#080d18")
    # The low wall at the edge of the roof
    s.rect(0, 694, 600, 48, "#17213a")
    s.rect(0, 688, 600, 14, "#33415e")
    s.promenade("#141d30", "#0b1120", "#0b1120")
    rain = "".join(f"M{x} {y}l-7 26" for x, y in ((s.random.randint(0, 610), s.random.randint(0, 880)) for _ in range(90)))
    s.path(rain, stroke="#a9c2ea", stroke_width=1.5, opacity=.4)
    s.save("night-watch")


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    basic("steel", "#10141a", "#1c2634", "#6d8bb0")
    basic("graphite", "#0e0f11", "#1b1d21", "#73777f")
    basic("crimson", "#140c0f", "#2a141a", "#a34a58")
    for scene in (philadelphia, new_york, tokyo, paris, giza, center_court, final_form, neon_district, retro_grid, night_watch):
        scene()
