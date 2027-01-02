# Shape of the hill (escape fire Short), shared by Blender (escworld.py) and the picture mixer (tools/esc_comp.py): numpy only.
import numpy as np
_R = np.random.RandomState(11).rand(256, 256).astype(np.float64)
sm = lambda v: (lambda t: t * t * (3 - 2 * t))(np.clip(v, 0.0, 1.0))
def vn(x, y, s=0):
    """smooth value noise 0..1"""
    x = np.asarray(x, np.float64) + s * 37.31; y = np.asarray(y, np.float64) + s * 61.73; i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); u, v = x - i, y - j; u = u * u * u * (u * (u * 6 - 15) + 10); v = v * v * v * (v * (v * 6 - 15) + 10); g = lambda a, b: _R[a & 255, b & 255]
    return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v
def fbm(x, y, s=0, o=4):
    r, w, t = 0.0, 1.0, 0.0
    for k in range(o): r = r + w * vn(x, y, s + k); t += w; w *= 0.5; x, y = 2.03 * (0.8 * x - 0.6 * y), 2.03 * (0.6 * x + 0.8 * y)
    return r / t
SL = 0.56; RIDGE, FOOT = 92.0, -125.0                                                              # 29 degrees; y of the ridge top and of the gulch floor
def H(x, y):
    """height of the ground at x, y"""
    x, y = np.asarray(x, np.float64), np.asarray(y, np.float64); k = 9.0; up = -k * np.logaddexp(-y / k, -RIDGE / k); up = k * np.logaddexp(up / k, FOOT / k); z = SL * up                       # slope, rounded ridge above, flat floor below
    z = z - 0.10 * np.maximum(y - RIDGE - 6, 0) - 0.0004 * np.maximum(y - RIDGE - 6, 0) ** 2 * (y < 700)                                                                                           # falls away behind the ridge
    f = np.maximum(FOOT - 22 - y, 0); z = z + 0.50 * f * (1 - 0.00052 * np.minimum(f, 700)) * (0.72 + 0.56 * fbm(x / 210.0, y / 210.0, 41, 3))                                                     # far side of the gulch
    w = np.clip((np.abs(y) + 20) / 90, 0.25, 1); z = z + w * (7.0 * (fbm(x / 75.0 + 3, y / 95.0, 21, 3) - 0.5)) + 1.3 * (fbm(x / 13.0, y / 13.0, 31, 3) - 0.5) + 0.20 * (vn(x / 1.9, y / 1.9, 51) - 0.5)
    return z + np.clip((f - 60) / 260, 0, 1) * 70 * (fbm(x / 290.0, y / 290.0, 61, 4) - 0.5)
if __name__ == "__main__":
    y = np.array([-600, -300, -150, -125, -60, 0, 60, 92, 130, 300.0]); print(np.round(H(0 * y, y), 1))
