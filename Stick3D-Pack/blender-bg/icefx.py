# numpy pictures for the frozen-lake cutaway (no bpy): the glowing pressure wave on the water face, and the fracture webs.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

CY, AM, RD = np.array([0.0, 0.78, 1.0]), np.array([1.0, 0.70, 0.10]), np.array([1.0, 0.30, 0.06])

def ramp(h):
    """wave colour: h 0 cyan, 0.5 amber, 1 orange-red (arrays)"""
    h = np.clip(h, 0, 1)[..., None]; a = np.clip(h * 2, 0, 1); b = np.clip(h * 2 - 1, 0, 1)
    return (CY * (1 - a) + AM * a) * (1 - b) + RD * b

def water_glow(x0, x1, z0, z1, W, H, wfn, ice_h, A, xc, heat, tphys, weight=0.0, seed=3):
    """emission picture of the water face (x right, z up) seen straight on. wfn(x) = ice top height. returns uint8 RGB (sRGB-ish, shader multiplies)"""
    x = np.linspace(x0, x1, W)[None, :]; z = np.linspace(z1, z0, H)[:, None]
    zb = (wfn(x[0]) - ice_h)[None, :]; d = np.maximum(zb - z, 0.0) + 1e-4          # depth below the ice bottom
    inside = (z <= zb).astype(np.float32)
    rho = np.sqrt(((x - xc) / 1.0) ** 2 + (d / 1.0) ** 2)
    sig = 2.1 + 0.8 * (1 - A)
    p = A * np.exp(-((x - xc) / sig) ** 2) * np.exp(-d / (1.35 + 1.1 * A))           # pressure under the crest
    ring = np.cos(2 * math.pi * (rho * 0.42 - tphys * 0.30))                          # isobars that creep forward
    iso = np.clip((ring - 0.86) / 0.14, 0, 1) * np.clip(p * 2.2, 0, 1) * np.exp(-rho / 6.0)
    hh = np.clip(heat * 1.05 + (p - 0.5) * 0.35, 0, 1)
    col = ramp(hh)
    glow = (p ** 1.4 * 0.55 + iso * 1.0)[..., None]
    img = col * glow
    amb = 0.12 * np.exp(-d / 2.4) + 0.04 * np.exp(-d / 8.0)                                  # the water glows faintly under the ice, darker with depth
    hw = float(np.clip(heat, 0, 1)) ** 1.4
    ambc = np.array([0.02, 0.28, 0.42]) * (1 - hw) + np.array([0.30, 0.045, 0.02]) * hw
    img = img + ambc * amb[..., None]
    # weight bowl: faint cold glow under the truck + the water pushed out sideways
    pw = weight * 0.6 * np.exp(-((x + 2.6) / 3.1) ** 2) * np.exp(-d / 1.15)
    img = img + np.array([0.15, 0.55, 0.9]) * pw[..., None]
    # thin bright line just under the ice (the pressed water surface) and drifting plankton specks for depth
    rim = np.exp(-d / 0.035) * (0.45 + 0.9 * np.clip(p * 3, 0, 1))
    img = img + ramp(hh) * rim[..., None] * 0.9
    rng = np.random.default_rng(seed); n = 520
    sx = rng.uniform(x0, x1, n); sz = rng.uniform(z0, 0, n); ph = rng.uniform(0, 6.28, n)
    ix = ((sx + 0.3 * np.sin(tphys * 0.6 + ph) - x0) / (x1 - x0) * (W - 1)).astype(int); iz = ((z1 - (sz + 0.15 * np.cos(tphys * 0.5 + ph))) / (z1 - z0) * (H - 1)).astype(int)
    ok = (ix >= 0) & (ix < W) & (iz >= 0) & (iz < H)
    spk = np.zeros((H, W), np.float32); spk[iz[ok], ix[ok]] = 0.5 + 0.5 * np.sin(tphys * 2 + ph[ok])
    spk = np.array(Image.fromarray((spk * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1))) / 255.0
    img = img + spk[..., None] * np.array([0.35, 0.6, 0.8]) * 1.4 * inside[..., None]
    img = img * inside[..., None]
    return (np.clip(img, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)

def crack_web(path, w=2048, h=512, seed=11, branches=1):
    """fracture network rising from the bottom edge to the top: R = line, G = birth time 0..1 along the path (grows from the root). returns the file"""
    rng = np.random.default_rng(seed); im = Image.new("RGB", (w, h), (0, 0, 0)); dr = ImageDraw.Draw(im)
    def walk(x, y, ang, length, birth0, width, depth):
        step = 5.0; n = int(length / step); b = birth0
        for i in range(n):
            ang += rng.normal(0, 0.28); nx, ny = x + math.cos(ang) * step, y + math.sin(ang) * step
            b = birth0 + (i + 1) * step / 2600.0
            dr.line([(x, y), (nx, ny)], fill=(255, int(min(255, b * 255)), 0), width=width)
            x, y = nx, ny
            if y < -10 or x < 0 or x > w: return
            if depth < 3 and rng.random() < 0.075: walk(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.1), length * rng.uniform(0.3, 0.6), b, max(2, width - 1), depth + 1)
    for k in range(14):  # many roots along the bottom, all reaching upwards under the tyres
        x0 = w * (0.18 + 0.64 * rng.random()); walk(x0, h - 4, -math.pi / 2 + rng.normal(0, 0.25), h * rng.uniform(0.9, 1.5), rng.uniform(0, 0.12), 4, 0)
    # a few long horizontal fractures along the stressed band
    for k in range(5):
        y0 = h * rng.uniform(0.25, 0.8); x0 = w * rng.uniform(0.25, 0.5); walk(x0, y0, rng.normal(0, 0.12) * 0.0 + 0.0, w * 0.3, rng.uniform(0.1, 0.35), 3, 1)
    im = im.filter(ImageFilter.GaussianBlur(0.8)); im.save(path); return path

def crack_top(path, n=1024, seed=5):
    """radial web seen from above (for the ice surface under the tyres)"""
    rng = np.random.default_rng(seed); im = Image.new("RGB", (n, n), (0, 0, 0)); dr = ImageDraw.Draw(im); c = n / 2
    def walk(x, y, ang, length, b0, width, depth):
        step = 6.0
        for i in range(int(length / step)):
            ang += rng.normal(0, 0.22); nx, ny = x + math.cos(ang) * step, y + math.sin(ang) * step; b = b0 + (i + 1) * step / 1500.0
            dr.line([(x, y), (nx, ny)], fill=(255, int(min(255, b * 255)), 0), width=width); x, y = nx, ny
            if depth < 3 and rng.random() < 0.09: walk(x, y, ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.2), length * rng.uniform(0.3, 0.55), b, max(2, width - 1), depth + 1)
    for k in range(26): walk(c, c, 2 * math.pi * k / 26 + rng.normal(0, 0.1), n * rng.uniform(0.3, 0.5), 0.0, 5, 0)
    im = im.filter(ImageFilter.GaussianBlur(0.8)); im.save(path); return path
