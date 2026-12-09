import math
from pathlib import Path

ROOT = Path(__file__).parent

THEMES = {
    "dark": {
        "bg": "#13171F",
        "ink": "#E6EDF3",
        "blue": "#7AA2F7",
        "violet": "#BB9AF7",
        "green": "#74D49E",
        "amber": "#FF9E64",
        "teal": "#73DACA",
        "shade": "#000000",
        "light": "#FFFFFF",
    },
    "light": {
        "bg": "#F6F8FA",
        "ink": "#1F2328",
        "blue": "#2F6FE4",
        "violet": "#8B5CF6",
        "green": "#2E9E6A",
        "amber": "#F08A1F",
        "teal": "#1F8A7E",
        "shade": "#000000",
        "light": "#FFFFFF",
    },
}

GUIDE = "#9AA4B2"


def mix(first, second, ratio):
    channels = [
        round(int(first[i:i + 2], 16) * (1 - ratio) + int(second[i:i + 2], 16) * ratio)
        for i in (1, 3, 5)
    ]

    return "#" + "".join(f"{channel:02X}" for channel in channels)


def point(cx, cy, radius, degrees):
    radians = math.radians(degrees)

    return cx + radius * math.cos(radians), cy + radius * math.sin(radians)


def circle_path(cx, cy, radius):
    return (
        f"M{cx - radius:.3f} {cy:.3f}"
        f"a{radius:.3f} {radius:.3f} 0 1 0 {2 * radius:.3f} 0"
        f"a{radius:.3f} {radius:.3f} 0 1 0 {-2 * radius:.3f} 0Z"
    )


def sector(cx, cy, outer, inner, start, end, clockwise):
    sweep = 1 if clockwise else 0
    large = 1 if abs(end - start) > 180 else 0
    ox1, oy1 = point(cx, cy, outer, start)
    ox2, oy2 = point(cx, cy, outer, end)
    ix1, iy1 = point(cx, cy, inner, start)
    ix2, iy2 = point(cx, cy, inner, end)

    return (
        f"M{ox1:.3f} {oy1:.3f}A{outer} {outer} 0 {large} {sweep} {ox2:.3f} {oy2:.3f}"
        f"L{ix2:.3f} {iy2:.3f}A{inner} {inner} 0 {large} {1 - sweep} {ix1:.3f} {iy1:.3f}Z"
    )


class Fold:
    slug = "fold"
    title = "Fold"
    idea = "One ribbon folded into an S. Many services, one continuous surface — and the fold shows where the light changes sides."
    center_line = 10.5
    thickness = 10.5
    upper, lower = 21.5, 42.5
    terminal = 35

    def upper_path(self):
        outer = self.center_line + self.thickness / 2
        inner = self.center_line - self.thickness / 2

        return sector(32, self.upper, outer, inner, -self.terminal, -270, False)

    def lower_path(self):
        outer = self.center_line + self.thickness / 2
        inner = self.center_line - self.thickness / 2

        return sector(32, self.lower, outer, inner, -90, 180 - self.terminal, True)

    def color(self, c, uid, size=None):
        top = mix(c["violet"], c["light"], 0.2)
        joint_light = c["blue"]
        joint_dark = mix(c["blue"], c["shade"], 0.45)
        bottom = mix(c["blue"], c["light"], 0.25)

        return f"""<defs>
<linearGradient id="{uid}-u" gradientUnits="userSpaceOnUse" x1="44" y1="6" x2="24" y2="37">
<stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{joint_light}"/></linearGradient>
<linearGradient id="{uid}-l" gradientUnits="userSpaceOnUse" x1="32" y1="27" x2="30" y2="58">
<stop offset="0" stop-color="{joint_dark}"/><stop offset="0.55" stop-color="{c['blue']}"/><stop offset="1" stop-color="{bottom}"/></linearGradient>
</defs>
<path d="{self.lower_path()}" fill="url(#{uid}-l)"/>
<path d="{self.upper_path()}" fill="url(#{uid}-u)"/>"""

    def mono(self, ink, size=None):
        return f'<path d="{self.lower_path()}{self.upper_path()}" fill="{ink}"/>'

    def guides(self):
        outer = self.center_line + self.thickness / 2
        inner = self.center_line - self.thickness / 2

        return "".join(
            f'<circle cx="32" cy="{cy}" r="{radius}"/>'
            for cy in (self.upper, self.lower)
            for radius in (outer, inner)
        ) + '<line x1="32" y1="0" x2="32" y2="64"/><line x1="0" y1="32" x2="64" y2="32"/>'


class Many:
    slug = "many"
    title = "Many"
    idea = "Dozens of services, one picture. Every dot is a service; together they form a lit sphere — the whole system at a glance."
    radius = 28

    def dots(self, step):
        light = (-0.55, -0.6, 0.58)
        norm = math.sqrt(sum(value * value for value in light))
        light = tuple(value / norm for value in light)
        dots = []
        rings = round((self.radius - step / 2) / step)
        for ring in range(0, rings + 1):
            distance = ring * (self.radius - step * 0.48) / rings
            count = max(1, round(2 * math.pi * distance / step))
            for index in range(count):
                angle = 2 * math.pi * index / count + (ring % 2) * math.pi / count
                x, y = 32 + distance * math.cos(angle), 32 + distance * math.sin(angle)
                dx, dy = (x - 32) / self.radius, (y - 32) / self.radius
                dz = math.sqrt(max(0.0, 1 - dx * dx - dy * dy))
                intensity = max(0.0, dx * light[0] + dy * light[1] + dz * light[2])
                dots.append((x, y, step * 0.5 * (0.38 + 0.62 * intensity), intensity))

        return dots

    def step(self, size):
        return 14 if size and size <= 16 else 10 if size and size <= 32 else 7

    def color(self, c, uid, size=None):
        deep = mix(c["violet"], c["shade"], 0.15)
        bright = mix(c["blue"], c["light"], 0.35)

        return "".join(
            f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}" fill="{mix(deep, bright, intensity)}"/>'
            for x, y, r, intensity in self.dots(self.step(size))
        )

    def mono(self, ink, size=None):
        return f'<g fill="{ink}">' + "".join(
            f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r:.3f}"/>' for x, y, r, _ in self.dots(self.step(size))
        ) + "</g>"

    def guides(self):
        step = self.step(None)
        rings = round((self.radius - step / 2) / step)

        return "".join(
            f'<circle cx="32" cy="32" r="{ring * (self.radius - step * 0.48) / rings:.3f}"/>' for ring in range(1, rings + 1)
        ) + '<line x1="32" y1="32" x2="10" y2="8"/>'


class Scan:
    slug = "scan"
    title = "Scan"
    idea = "A sphere read line by line, the way Sense reads every session and every request. The lines thin out where the light falls."
    radius = 28
    gaps = [1.6, 2.2, 2.8, 3.4, 4.0]

    def bands(self):
        weights = [1.9, 1.5, 1.15, 0.85, 0.6, 0.4]
        total = sum(weights)
        heights = [(2 * self.radius - sum(self.gaps)) * weight / total for weight in weights]
        y = 32 - self.radius
        bands = []
        for index, band in enumerate(heights):
            bands.append((y, band))
            y += band + (self.gaps[index] if index < len(self.gaps) else 0)

        return bands

    def clip(self, uid):
        return f'<clipPath id="{uid}-c"><circle cx="32" cy="32" r="{self.radius}"/></clipPath>'

    def rects(self):
        return "".join(f'<rect x="0" y="{y:.3f}" width="64" height="{h:.3f}"/>' for y, h in self.bands())

    def color(self, c, uid, size=None):
        return f"""<defs>{self.clip(uid)}
<linearGradient id="{uid}-g" gradientUnits="userSpaceOnUse" x1="20" y1="4" x2="44" y2="60">
<stop offset="0" stop-color="{mix(c['blue'], c['light'], 0.3)}"/><stop offset="0.55" stop-color="{c['blue']}"/>
<stop offset="1" stop-color="{mix(c['violet'], c['shade'], 0.1)}"/></linearGradient></defs>
<g clip-path="url(#{uid}-c)" fill="url(#{uid}-g)">{self.rects()}</g>"""

    def mono(self, ink, size=None):
        uid = f"scan-mono-{abs(hash(ink)) % 10000}-{size}"

        return f'<defs>{self.clip(uid)}</defs><g clip-path="url(#{uid}-c)" fill="{ink}">{self.rects()}</g>'

    def guides(self):
        return f'<circle cx="32" cy="32" r="{self.radius}"/>' + "".join(
            f'<line x1="0" y1="{y:.3f}" x2="64" y2="{y:.3f}"/>' for y, _ in self.bands()
        )


class Focus:
    slug = "focus"
    title = "Focus"
    idea = "A heavy ring with one opening and one dot inside it: out of the whole platform, the one service that needs you now."
    outer, inner = 28, 15
    gap = 62
    angle = -45

    def ring(self):
        return sector(32, 32, self.outer, self.inner, self.angle + self.gap / 2, self.angle - self.gap / 2 + 360, True)

    def dot(self):
        middle = (self.outer + self.inner) / 2

        return point(32, 32, middle, self.angle), (self.outer - self.inner) / 2

    def color(self, c, uid, size=None):
        (dx, dy), r = self.dot()

        return f"""<defs><linearGradient id="{uid}-g" x1="0.15" y1="0.1" x2="0.85" y2="0.95">
<stop offset="0" stop-color="{mix(c['blue'], c['light'], 0.25)}"/><stop offset="1" stop-color="{mix(c['violet'], c['shade'], 0.1)}"/></linearGradient></defs>
<path d="{self.ring()}" fill="url(#{uid}-g)"/>
<circle cx="{dx:.3f}" cy="{dy:.3f}" r="{r}" fill="{c['amber']}"/>"""

    def mono(self, ink, size=None):
        (dx, dy), r = self.dot()

        return f'<path d="{self.ring()}" fill="{ink}"/><circle cx="{dx:.3f}" cy="{dy:.3f}" r="{r}" fill="{ink}"/>'

    def guides(self):
        (dx, dy), r = self.dot()
        x1, y1 = point(32, 32, 32, self.angle + self.gap / 2)
        x2, y2 = point(32, 32, 32, self.angle - self.gap / 2)

        return (
            f'<circle cx="32" cy="32" r="{self.outer}"/><circle cx="32" cy="32" r="{self.inner}"/>'
            f'<line x1="32" y1="32" x2="{x1:.3f}" y2="{y1:.3f}"/><line x1="32" y1="32" x2="{x2:.3f}" y2="{y2:.3f}"/>'
        )


CONCEPTS = [Fold(), Many(), Scan(), Focus()]


def svg(body, size=None):
    width = f' width="{size}" height="{size}"' if size else ""

    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"{width}>{body}</svg>'


def construction(concept):
    grid = "".join(f'<line x1="{i}" y1="0" x2="{i}" y2="64"/><line x1="0" y1="{i}" x2="64" y2="{i}"/>' for i in range(8, 64, 8))

    return svg(
        f'<g stroke="{GUIDE}" stroke-width="0.12" opacity="0.5">{grid}</g>'
        f'<g opacity="0.14">{concept.mono("#1F2328")}</g>'
        f'<g fill="none" stroke="#2F6FE4" stroke-width="0.22">{concept.guides()}</g>'
    )


def lockup(concept, theme, uid):
    c = THEMES[theme]

    return f'<div class="lockup">{svg(concept.color(c, uid), 46)}<span>sense</span></div>'


def favicons(concept, theme, uid):
    c = THEMES[theme]
    marks = "".join(
        f'<span class="fav">{svg(concept.color(c, f"{uid}-{size}", size), size)}<em>{size}</em></span>'
        for size in (16, 24, 32)
    )

    return (
        f'<div class="favs">{marks}'
        f'<span class="tab">{svg(concept.color(c, f"{uid}-tab", 16), 16)}<b>Sense</b><i>×</i></span></div>'
    )


def section(index, concept):
    slug = concept.slug

    return f"""
<section class="concept">
  <header><span class="num">0{index}</span><h2>{concept.title}</h2><p>{concept.idea}</p></header>
  <div class="tiles">
    <figure class="tile build">{construction(concept)}<figcaption>Construction</figcaption></figure>
    <figure class="tile dark">{svg(concept.color(THEMES['dark'], f'{slug}-d'))}<figcaption>Dark</figcaption></figure>
    <figure class="tile light">{svg(concept.color(THEMES['light'], f'{slug}-l'))}<figcaption>Light</figcaption></figure>
    <figure class="tile mono-white">{svg(concept.mono('#111418'))}<figcaption>Mono</figcaption></figure>
    <figure class="tile mono-black">{svg(concept.mono('#FFFFFF'))}<figcaption>Mono</figcaption></figure>
  </div>
  <div class="row">
    <div class="wide on-dark">{lockup(concept, 'dark', f'{slug}-ld')}{favicons(concept, 'dark', f'{slug}-fd')}</div>
    <div class="wide on-light">{lockup(concept, 'light', f'{slug}-ll')}{favicons(concept, 'light', f'{slug}-fl')}</div>
  </div>
</section>"""


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sense logo concepts</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@500;600&family=Inter:wght@400;500&display=swap">
<style>
:root { --page: #EEF1F4; --text: #1F2328; --soft: #6E7781; }
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--text); font: 14px/1.5 Inter, -apple-system, sans-serif; }
main { max-width: 1180px; margin: 0 auto; padding: 56px 24px 72px; }
h1 { font: 600 30px/1.2 "Inter Tight", Inter, sans-serif; letter-spacing: -0.025em; margin: 0 0 8px; }
.lead { color: var(--soft); margin: 0 0 48px; max-width: 640px; }
.concept { margin-bottom: 56px; }
.concept header { display: flex; align-items: baseline; gap: 14px; margin-bottom: 16px; flex-wrap: wrap; }
.num { font: 500 13px/1 Inter, sans-serif; color: var(--soft); font-variant-numeric: tabular-nums; }
h2 { font: 600 22px/1.2 "Inter Tight", Inter, sans-serif; letter-spacing: -0.02em; margin: 0; }
.concept p { margin: 0; color: var(--soft); }
.tiles { display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }
.tile { margin: 0; aspect-ratio: 1; border-radius: 14px; position: relative; display: grid; place-items: center; }
.tile svg { width: 58%; height: 58%; }
.tile.build svg { width: 86%; height: 86%; }
.tile figcaption { position: absolute; left: 14px; bottom: 10px; font-size: 11px; letter-spacing: 0.02em; opacity: 0.5; }
.build { background: #FFFFFF; }
.dark, .on-dark, .mono-black { background: #13171F; color: #E6EDF3; }
.light, .on-light { background: #F6F8FA; color: #1F2328; box-shadow: inset 0 0 0 1px #E1E6EB; }
.mono-white { background: #FFFFFF; }
.row { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 10px; }
.wide { border-radius: 14px; padding: 28px 28px 22px; display: flex; flex-direction: column; gap: 26px; }
.lockup { display: flex; align-items: center; gap: 14px; }
.lockup span { font: 600 50px/1 "Inter Tight", Inter, sans-serif; letter-spacing: -0.045em; padding-bottom: 6px; }
.favs { display: flex; align-items: flex-end; gap: 16px; }
.fav { display: inline-flex; flex-direction: column; align-items: center; gap: 6px; }
.fav em { font-style: normal; font-size: 10px; opacity: 0.5; }
.tab { margin-left: auto; display: inline-flex; align-items: center; gap: 8px; padding: 8px 12px; border-radius: 9px 9px 0 0; font-size: 12px; min-width: 170px; }
.tab b { font-weight: 500; }
.tab i { font-style: normal; margin-left: auto; opacity: 0.45; }
.on-dark .tab { background: #222934; }
.on-light .tab { background: #FFFFFF; box-shadow: 0 0 0 1px #E1E6EB; }
svg { display: block; flex: none; }
@media (max-width: 900px) { .tiles { grid-template-columns: repeat(2, 1fr); } .row { grid-template-columns: 1fr; } }
</style>
</head>
<body>
<main>
<h1>Sense — logo concepts</h1>
<p class="lead">Four solid marks, each drawn from what Sense does for teams that own dozens of services. Each in color for both themes, in one color, with the wordmark, and at 16, 24 and 32 px.</p>
__SECTIONS__
</main>
</body>
</html>
"""


def main():
    concepts = ROOT / "concepts"
    concepts.mkdir(exist_ok=True)
    for stale in concepts.glob("*.svg"):
        stale.unlink()
    for concept in CONCEPTS:
        for theme, colors in THEMES.items():
            (concepts / f"{concept.slug}-{theme}.svg").write_text(svg(concept.color(colors, concept.slug)) + "\n")
        (concepts / f"{concept.slug}-mono.svg").write_text(svg(concept.mono("currentColor")) + "\n")
    sections = "".join(section(index, concept) for index, concept in enumerate(CONCEPTS, start=1))
    (ROOT / "index.html").write_text(PAGE.replace("__SECTIONS__", sections))


if __name__ == "__main__":
    main()
