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


class Wave:
    slug = "wave"
    title = "Wave"
    idea = "A sphere woven from signals. Every band is one period of a wave: telemetry from dozens of services settling into one coherent whole."
    radius = 28

    def gaps(self, size):
        if size and size <= 32:
            return [(20.5, 4.5), (32, 5.5), (43.5, 4.5)], (3.6, 9)

        return [(15.6, 3.4), (26.4, 5.4), (37.6, 5.4), (48.4, 3.4)], (1.8, 7.5)

    def centre(self, base, amplitude, x):
        return base + amplitude * math.sin(math.pi * (x - 32) / 26)

    def gap_shape(self, base, amplitude, widths):
        thin, wide = widths
        xs = [-2 + 68 * index / 200 for index in range(201)]

        def half(x):
            return (thin + (wide - thin) * min(1.0, abs(x - 32) / 28) ** 2.2) / 2

        upper = [(x, self.centre(base, amplitude, x) - half(x)) for x in xs]
        lower = [(x, self.centre(base, amplitude, x) + half(x)) for x in reversed(xs)]

        return "M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in upper + lower) + "Z"

    def gap_path(self, base, amplitude):
        return "M" + "L".join(
            f"{x:.3f} {self.centre(base, amplitude, x):.3f}" for x in [-2 + 68 * index / 160 for index in range(161)]
        )

    def mask(self, uid, size):
        gaps, widths = self.gaps(size)
        shapes = "".join(f'<path d="{self.gap_shape(base, amplitude, widths)}" fill="#000"/>' for base, amplitude in gaps)

        return (
            f'<mask id="{uid}-m" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
            f'<circle cx="32" cy="32" r="{self.radius}" fill="#fff"/>{shapes}</mask>'
        )

    def color(self, c, uid, size=None):
        return f"""<defs>{self.mask(uid, size)}
<linearGradient id="{uid}-g" gradientUnits="userSpaceOnUse" x1="50" y1="5" x2="16" y2="60">
<stop offset="0" stop-color="{mix(c['amber'], c['light'], 0.35)}"/>
<stop offset="0.3" stop-color="{c['amber']}"/>
<stop offset="0.62" stop-color="{c['violet']}"/>
<stop offset="1" stop-color="{c['blue']}"/></linearGradient></defs>
<circle cx="32" cy="32" r="{self.radius}" fill="url(#{uid}-g)" mask="url(#{uid}-m)"/>"""

    def mono(self, ink, size=None):
        uid = f"wave-mono-{abs(hash(ink)) % 10000}-{size}"

        return f'<defs>{self.mask(uid, size)}</defs><circle cx="32" cy="32" r="{self.radius}" fill="{ink}" mask="url(#{uid}-m)"/>'

    def guides(self):
        gaps, _ = self.gaps(None)

        return f'<circle cx="32" cy="32" r="{self.radius}"/>' + "".join(
            f'<path d="{self.gap_path(base, amplitude)}"/><line x1="0" y1="{base}" x2="64" y2="{base}"/>'
            for base, amplitude in gaps
        )


class Echo:
    slug = "echo"
    title = "Echo"
    idea = "A core and the signals around it. The system speaks, Sense listens: three growing waves, each cut from one circle around the core."
    core_x = 13.6
    core_radius = 9
    width = 8.4
    gap = 3.8
    count = 3

    def slices(self):
        slices = []
        start = self.core_x + self.core_radius + self.gap
        for _ in range(self.count):
            radius = start + self.width - self.core_x
            distance = start - self.core_x
            half = math.sqrt(radius * radius - distance * distance)
            slices.append((start, radius, half))
            start += self.width + self.gap

        return slices

    def slice_path(self, start, radius, half):
        return (
            f"M{start:.3f} {32 - half:.3f}"
            f"A{radius:.3f} {radius:.3f} 0 0 1 {start:.3f} {32 + half:.3f}Z"
        )

    def color(self, c, uid, size=None):
        colors = [c["violet"], c["blue"], c["teal"]]
        slices = "".join(
            f'<path d="{self.slice_path(*shape)}" fill="{color}" stroke="{color}" stroke-width="1.6" stroke-linejoin="round"/>'
            for shape, color in zip(self.slices(), colors)
        )

        return f'<circle cx="{self.core_x}" cy="32" r="{self.core_radius}" fill="{c["amber"]}"/>{slices}'

    def mono(self, ink, size=None):
        slices = "".join(
            f'<path d="{self.slice_path(*shape)}" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/>'
            for shape in self.slices()
        )

        return f'<g fill="{ink}"><circle cx="{self.core_x}" cy="32" r="{self.core_radius}"/>{slices}</g>'

    def guides(self):
        return f'<circle cx="{self.core_x}" cy="32" r="{self.core_radius}"/>' + "".join(
            f'<circle cx="{self.core_x}" cy="32" r="{radius:.3f}"/><line x1="{start:.3f}" y1="0" x2="{start:.3f}" y2="64"/>'
            for start, radius, _ in self.slices()
        )


CONCEPTS = [Wave(), Echo()]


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
<p class="lead">Two marks drawn from what Sense does: it listens to signals from dozens of services and turns them into one picture. Each in color for both themes, in one color, with the wordmark, and at 16, 24 and 32 px.</p>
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
