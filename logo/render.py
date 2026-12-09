import sys
import numpy as np
from PIL import Image

def norm(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)

def hexrgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], dtype=float) / 255

def ribbon(span=np.radians(76), tilt=np.radians(18), width=0.52, thick=0.24, twist=np.radians(160), nu=3600, nphi=1000):
    u = np.linspace(-span, span, nu)[:, None]
    phi = np.linspace(0, 2 * np.pi, nphi, endpoint=False)[None, :]
    su, cu = np.sin(u), np.cos(u)
    c = np.stack([su, cu * np.cos(tilt), cu * np.sin(tilt)], -1) * np.ones_like(phi)[..., None]
    t = np.stack([cu, -su * np.cos(tilt), -su * np.sin(tilt)], -1) * np.ones_like(phi)[..., None]
    lat = np.array([0, -np.sin(tilt), np.cos(tilt)])
    psi = twist / 2 * (u / span)
    w = np.cos(psi)[..., None] * lat + np.sin(psi)[..., None] * c
    w = norm(w)
    n = norm(np.cross(t, w))
    s = np.abs(u / span)
    h = width / 2 * np.clip(1 - s ** 6, 0, 1) ** 0.5
    tk = thick / 2 * np.clip(1 - s ** 6, 0, 1) ** 0.5
    cphi, sphi = np.cos(phi)[..., None], np.sin(phi)[..., None]
    p = c + h[..., None] * cphi * w + tk[..., None] * sphi * n
    normal = norm(cphi * w * (tk[..., None] + 1e-6) + sphi * n * (h[..., None] + 1e-6))
    return p.reshape(-1, 3), normal.reshape(-1, 3), np.broadcast_to(u, p.shape[:2]).reshape(-1)

def render(colors, size=1300, out="out.png", spin=0.0, bg=None):
    top_p, top_n, top_u = ribbon()
    bot_p, bot_n = top_p * [1, -1, 1], top_n * [1, -1, 1]
    p = np.concatenate([top_p, bot_p]); n = np.concatenate([top_n, bot_n])
    rot = np.array([[np.cos(spin), -np.sin(spin), 0], [np.sin(spin), np.cos(spin), 0], [0, 0, 1]])
    p = p @ rot.T; n = n @ rot.T
    light = norm(np.array([-0.55, 0.75, 0.65]))
    view = np.array([0, 0, 1.0])
    half = norm(light + view)
    ndl = (n @ light)
    diffuse = np.clip((ndl + 0.45) / 1.45, 0, 1)
    spec = np.clip(n @ half, 0, 1) ** 10
    rim = (1 - np.clip(n @ view, 0, 1)) ** 3
    stops = [hexrgb(c) for c in colors]
    g = np.clip((1.05 - p[:, 0]) / 2.1 * 0.8 + (1.05 - np.abs(p[:, 1])) / 2.1 * 0.2, 0, 1)
    seg = np.minimum((g * (len(stops) - 1)).astype(int), len(stops) - 2)
    f = (g * (len(stops) - 1) - seg)[:, None]
    base = np.array(stops)[seg] * (1 - f) + np.array(stops)[seg + 1] * f
    shadow_tint = base * np.array([0.78, 0.6, 0.62])
    col = shadow_tint * (1 - diffuse[:, None]) + base * diffuse[:, None]
    col = col * (0.6 + 0.5 * diffuse[:, None]) + 0.12 * spec[:, None] + 0.18 * rim[:, None] * base
    col = np.clip(col, 0, 1)
    scale = size / 2.56
    px = ((p[:, 0] + 1.28) * scale).astype(int)
    py = ((1.28 - p[:, 1]) * scale).astype(int)
    inside = (px >= 0) & (px < size) & (py >= 0) & (py < size)
    px, py, col, z = px[inside], py[inside], col[inside], p[inside, 2]
    idx = py * size + px
    order = np.lexsort((z, idx))
    idx, col = idx[order], col[order]
    last = np.ones(len(idx), bool)
    last[:-1] = idx[1:] != idx[:-1]
    img = np.zeros((size * size, 4))
    img[idx[last], :3] = col[last]
    img[idx[last], 3] = 1
    img = img.reshape(size, size, 4)
    im = Image.fromarray((img * 255).astype(np.uint8), "RGBA").resize((size // 2, size // 2), Image.LANCZOS)
    if bg:
        back = Image.new("RGBA", im.size, bg); back.alpha_composite(im); im = back
    im.save(out)

if __name__ == "__main__":
    render(["#FFF0B8", "#FFC772", "#FF9E64", "#F2784A"], out="mark-dark.png")
    render(["#FFD66B", "#FFB23E", "#F08A1F", "#D9661A"], out="mark-light.png")
    render(["#E9DEFF", "#BB9AF7", "#7AA2F7", "#5A7FE0"], out="mark-violet.png")
