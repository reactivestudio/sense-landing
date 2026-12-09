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


class Blades:
    radius = 28
    drift = 0.0
    arch = 2.6

    def gaps(self, size):
        if size and size <= 32:
            return [(-9.6, 1.8), (9.6, 1.8)], 3.6, 12

        return [(-16.4, 2.0), (-5.6, 2.4), (5.6, 2.4), (16.4, 2.0)], 2.4, 8.2

    def gap_shape(self, base, amplitude, index, thin, wide):
        half_width = math.sqrt(self.radius ** 2 - base ** 2)
        phase = self.drift * (index - 1.5)
        xs = [-4 + 72 * step / 240 for step in range(241)]

        def centre(x):
            u = (x - 32) / half_width
            arch = self.arch * (1 - min(1.0, ((x - 32) / self.radius) ** 2))

            return 32 + base - arch + amplitude * math.sin(math.pi * u + phase)

        def half(x):
            t = min(1.3, abs(x - 32) / half_width)

            return (thin + (wide - thin) * t ** 2.6) / 2

        upper = [(x, centre(x) - half(x)) for x in xs]
        lower = [(x, centre(x) + half(x)) for x in reversed(xs)]

        return "M" + "L".join(f"{x:.3f} {y:.3f}" for x, y in upper + lower) + "Z"

    def mask(self, uid, size):
        gaps, thin, wide = self.gaps(size)
        shapes = "".join(
            f'<path d="{self.gap_shape(base, amplitude, index, thin, wide)}" fill="#000"/>'
            for index, (base, amplitude) in enumerate(gaps)
        )

        return (
            f'<mask id="{uid}-m" maskUnits="userSpaceOnUse" x="0" y="0" width="64" height="64">'
            f'<circle cx="32" cy="32" r="{self.radius}" fill="#fff"/>{shapes}</mask>'
        )

    def color(self, c, uid, size=None):
        sphere = f'<circle cx="32" cy="32" r="{self.radius}"'

        return f"""<defs>{self.mask(uid, size)}
<linearGradient id="{uid}-g" gradientUnits="userSpaceOnUse" x1="18" y1="4" x2="40" y2="62">
<stop offset="0" stop-color="{mix(c['amber'], c['light'], 0.55)}"/>
<stop offset="0.3" stop-color="{c['amber']}"/>
<stop offset="0.66" stop-color="{c['violet']}"/>
<stop offset="1" stop-color="{c['blue']}"/></linearGradient>
<radialGradient id="{uid}-h" gradientUnits="userSpaceOnUse" cx="18" cy="18" r="36">
<stop offset="0" stop-color="#FFFFFF" stop-opacity="0.4"/>
<stop offset="1" stop-color="#FFFFFF" stop-opacity="0"/></radialGradient>
<radialGradient id="{uid}-s" gradientUnits="userSpaceOnUse" cx="46" cy="48" r="30">
<stop offset="0" stop-color="{c['blue']}" stop-opacity="0.5"/>
<stop offset="1" stop-color="{c['blue']}" stop-opacity="0"/></radialGradient>
</defs>
<g mask="url(#{uid}-m)">{sphere} fill="url(#{uid}-g)"/>{sphere} fill="url(#{uid}-s)"/>{sphere} fill="url(#{uid}-h)"/></g>"""

    def mono(self, ink, size=None):
        uid = f"{self.slug}-mono-{abs(hash(ink)) % 10000}-{size}"

        return f'<defs>{self.mask(uid, size)}</defs><circle cx="32" cy="32" r="{self.radius}" fill="{ink}" mask="url(#{uid}-m)"/>'

    def guides(self):
        gaps, thin, wide = self.gaps(None)

        return f'<circle cx="32" cy="32" r="{self.radius}"/>' + "".join(
            f'<path d="{self.gap_shape(base, amplitude, index, thin, wide)}"/>'
            for index, (base, amplitude) in enumerate(gaps)
        )


class Flow(Blades):
    slug = "flow"
    title = "Flow"
    idea = "A sphere cut by signal waves. Each band is one period of a wave and narrows to a point at the horizon: dozens of services, one calm system."


class Drift(Blades):
    slug = "drift"
    title = "Drift"
    idea = "The same sphere, each wave shifted a little further than the one above: the crests run down the sphere as an S."
    drift = 0.5


CONCEPTS = [Flow(), Drift()]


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
<p class="lead">One mark, two variants: a sphere built from signal waves. Sense listens to dozens of services and turns them into one picture. Each in color for both themes, in one color, with the wordmark, and at 16, 24 and 32 px.</p>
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
