"""In-between frames for shots with a held camera and one train on a straight track (no optical flow, so no ghost faces): every output pixel is traced to the
train's own box at the output time, carried along with the train to the nearest rendered frames, and read there. The rest is the still plate."""
import json, math
import numpy as np
from PIL import Image, ImageFilter
from scipy.ndimage import map_coordinates, uniform_filter, label, binary_fill_holes
SLOPE = math.atan(0.48); L_, R_ = 12.05, 1.10      # line of 48 %; the glass train's length and half width
def gust(t): e = min(1, max(0, (t - 18.45) / 0.75)); return 0.35 + 0.65 * max(0.0, math.sin((t - 20.21) * 4.0)) ** 1.5 * e * e * (3 - 2 * e)
POSE = {"A": lambda t: (0.6 + 2.2 * t, 0.003 * math.sin(t * 31), 0.0), "B": lambda t: (-3.5 + 2.4 * (t - 2.76), 0.0, 0.0), "L": lambda t: (4.0 + 3.0 * (min(t, 29.90) - 29.45), 0.0, 0.0),      # (metres up the line, lift, roll), as in pilatusshots.py
        "W": lambda t: (5.0 + 0.5 * (t - 18.41), 0.004 * gust(t), math.radians(-1.8 * gust(t) + 0.25 * gust(t) * math.sin(t * 19)))}
def mat(p):
    s, h, r = p; c, d = math.cos(SLOPE), math.sin(SLOPE); T = np.array([[c, 0, -d, 0], [0, 1, 0, 0], [d, 0, c, 0], [0, 0, 0, 1]], float); M = np.eye(4); M[0, 3], M[2, 3] = s, h
    R = np.eye(4); R[1, 1] = R[2, 2] = math.cos(r); R[2, 1], R[1, 2] = math.sin(r), -math.sin(r); return T @ M @ R
def moved(f, plate, thr=0.03, least=1500):
    """what is really different from the plate: pictures 0..1 in, a 0/255 mask out. Blurred first and small islands dropped, so render and JPEG noise never flickers in the still part"""
    d = np.abs(uniform_filter(f - plate, (5, 5, 0))).max(2) > thr; n, k = label(d); a = np.bincount(n.ravel()); a[0] = 0; d = binary_fill_holes((a > least * (f.shape[1] / 1080) ** 2)[n]); return np.asarray(Image.fromarray(d.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(7)))
class Warp:
    def __init__(self, shot, plate, times, frames, cam):
        """plate, frames: float arrays 0..1 (graded); raw masks come from their difference"""
        self.pose = POSE[shot]; self.P, self.ts, self.F = plate, times, frames; H, W = plate.shape[:2]; self.V = np.array(cam["M"]); self.f = cam["f"] * W / cam["w"]; self.c = (W / 2, H / 2); self.M = []
        for f in frames:
            self.M.append(np.asarray(Image.fromarray(moved(f, plate)).filter(ImageFilter.GaussianBlur(2)), np.float32) / 255)
        a = np.max(self.M, 0) > 0.02; ys, xs = np.where(a); m = 40; self.b = (max(0, ys.min() - m), min(H, ys.max() + m), max(0, xs.min() - m), min(W, xs.max() + m))
        y0, y1, x0, x1 = self.b; yy, xx = np.mgrid[y0:y1, x0:x1]; Vi = np.linalg.inv(self.V); self.o = Vi[:3, 3]; self.d = np.stack([(xx + .5 - self.c[0]) / self.f, -(yy + .5 - self.c[1]) / self.f, -np.ones_like(xx, float)], -1) @ Vi[:3, :3].T
    def local(self, t):
        """the point of the train (own frame) under every pixel at time t"""
        Mi = np.linalg.inv(mat(self.pose(t))); o = Mi[:3, :3] @ self.o + Mi[:3, 3]; d = self.d @ Mi[:3, :3].T; lo, hi = np.array([-0.1, -R_, 0.0]), np.array([L_ + 0.55, R_, 3.05])
        with np.errstate(divide="ignore", invalid="ignore"): a, b = (lo - o) / d, (hi - o) / d
        n = np.minimum(a, b).max(-1); f = np.maximum(a, b).min(-1); k = np.where((n < f) & (n > 0), n, -o[1] / d[..., 1]); return o + d * k[..., None]
    def sample(self, X, i):
        w = mat(self.pose(self.ts[i])); p = X @ w[:3, :3].T + w[:3, 3]; q = p @ self.V[:3, :3].T + self.V[:3, 3]; u = self.c[0] - self.f * q[..., 0] / q[..., 2] - .5; v = self.c[1] + self.f * q[..., 1] / q[..., 2] - .5
        return np.stack([map_coordinates(self.F[i][..., c], [v, u], order=1, mode="nearest") for c in range(3)], -1), map_coordinates(self.M[i], [v, u], order=1, mode="constant")[..., None]
    def at(self, t):
        ts = self.ts; i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t, "right")) - 1)); u = min(1.0, max(0.0, (t - ts[i]) / (ts[i + 1] - ts[i]))); w = min(1.0, max(0.0, (u - 0.3) / 0.4)); X = self.local(t); y0, y1, x0, x1 = self.b; bg = self.P[y0:y1, x0:x1]; r = 0
        for j, a in ((i, 1 - w), (i + 1, w)):
            if a > 0: c, m = self.sample(X, j); r = r + a * (bg * (1 - m) + c * m)
        return r
    def frame(self, t, blur=1 / 60):
        """half-open shutter: three moments averaged"""
        y0, y1, x0, x1 = self.b; out = self.P.copy(); out[y0:y1, x0:x1] = sum(self.at(t + q * blur / 2) for q in (-0.67, 0, 0.67)) / 3; return out
class Flow:
    """machinery that turns: dense optical flow both ways, checked against each other; where they disagree the nearer picture is taken, never a mix (no double teeth)"""
    def __init__(self, a, b):
        import cv2; self.cv = cv2; self.a, self.b = a, b; g = [cv2.cvtColor((x * 255).astype(np.uint8), cv2.COLOR_RGB2GRAY) for x in (a, b)]; dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(1)
        self.ab, self.ba = dis.calc(g[0], g[1], None), dis.calc(g[1], g[0], None); H, W = g[0].shape; self.yy, self.xx = np.mgrid[0:H, 0:W].astype(np.float32)
    def warp(self, im, fl): return self.cv.remap(im, self.xx + fl[..., 0], self.yy + fl[..., 1], self.cv.INTER_LINEAR, borderMode=self.cv.BORDER_REPLICATE)
    def at(self, u):
        if u < 0.02: return self.a
        if u > 0.98: return self.b
        A, B = self.warp(self.a, self.ba * u), self.warp(self.b, self.ab * (1 - u)); d = self.cv.GaussianBlur(np.abs(A - B).max(2), (0, 0), 3); w = np.float32(u); s = np.clip(d / 0.10, 0, 1); hard = np.float32(u > 0.5); k = (w * (1 - s) + hard * s)[..., None]; return A * (1 - k) + B * k
