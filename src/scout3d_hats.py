"""SCOUT 3D v1.0 帽幾何 —— 逐行對應 `src/three/hatShape.js` 嘅 Python 版。

為咩要有呢個檔（v3.12）：
  v3.11 雖然抄咗 1.0 嘅帽冠剖面，但高度／擺位／帽章位置仍然係「目測調到似」，
  同 SCOUT 3D 嘅模板差少少。用戶要求「全跟 SCOUT 3D，否則對唔上模板」，
  所以呢度唔再重新設計，而係**照 1.0 嘅算式直譯**：

    · `CROWNS` / `profile_at`      → 1.0 `hatShape.js` 嘅 Catmull-Rom 剖面
    · `crown_geometry`            → 1.0 `crownGeometry()`（單一條連續曲線掃掠）
    · `brim_geometry`             → 1.0 `brimGeometry()`（超橢圓薄板、圓邊）
    · `skull_at`                  → 1.0 `sculpt.js` `skullAt()`（膠邊貼頭骨）
    · `crown_top_at` / `crown_front_at` → 帽頂鈕／帽章貼帽面用嘅查詢

`scripts/compile_scout3d_hats.mjs` 會由 1.0 嘅 JS 直接產生
`assets/scout3d/hat_parity.json`；`scripts/check_scout3d_hat_parity.py`
逐點比對呢個檔嘅結果 —— 有 0.001 cm 差異就 fail，唔會靜靜雞走位。
"""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

# 1.0 `hatShape.js`：帽冠控制點 (t, a, b, n)
CROWNS: Dict[str, List[Tuple[float, float, float, float]]] = {
    "beret": [
        (0.00, 1.000, 1.000, 2.30),
        (0.18, 1.055, 1.060, 2.20),
        (0.42, 1.075, 1.090, 2.15),
        (0.68, 1.040, 1.050, 2.20),
        (0.88, 0.920, 0.920, 2.35),
        (1.00, 0.620, 0.620, 2.50),
    ],
    "bucket": [
        (0.00, 1.000, 1.000, 2.20),
        (0.35, 1.020, 1.020, 2.15),
        (0.70, 1.000, 1.000, 2.20),
        (0.90, 0.900, 0.900, 2.30),
        (1.00, 0.620, 0.620, 2.40),
    ],
    "cap": [
        (0.00, 0.940, 0.940, 2.50),
        (0.15, 1.000, 1.000, 2.35),
        (0.40, 1.020, 1.020, 2.30),
        (0.62, 0.960, 0.960, 2.35),
        (0.82, 0.820, 0.820, 2.40),
        (1.00, 0.550, 0.550, 2.45),
    ],
    "hard": [
        (0.00, 1.000, 1.000, 2.50),
        (0.55, 1.010, 1.010, 2.45),
        (0.88, 1.000, 1.000, 2.50),
        (1.00, 0.940, 0.940, 2.60),
    ],
    "sea": [
        (0.00, 1.000, 1.000, 2.40),
        (0.60, 1.020, 1.020, 2.40),
        (0.95, 1.040, 1.040, 2.45),
        (1.00, 1.000, 1.000, 2.50),
    ],
}

DOME_START = 0.62  # 1.0：帽冠 u 超過呢個值就開始收圓
BRIM_N = 5.5  # 1.0 `brimGeometry`：帽簷截面超橢圓指數

# 1.0 `sculpt.js` PROFILES.head（頭骨剖面，膠邊貼頭用）
_HEAD_PROFILE: List[Tuple[float, float, float]] = [
    (0.0, 0.30, 0.36),
    (0.08, 0.55, 0.60),
    (0.22, 0.78, 0.82),
    (0.40, 0.94, 0.96),
    (0.58, 1.00, 1.00),
    (0.74, 1.00, 0.98),
    (0.88, 0.94, 0.92),
    (0.96, 0.78, 0.76),
    (1.0, 0.52, 0.52),
]


def profile_at(kind: str, t: float) -> Tuple[float, float, float]:
    """1.0 `profileAt()`：Catmull-Rom（張力 0.5）插值 → (a, b, n)。"""
    P = CROWNS.get(kind) or CROWNS["cap"]
    tt = min(1.0, max(0.0, float(t)))
    i = 1
    while i < len(P) - 1 and tt > P[i][0]:
        i += 1
    p0 = P[max(0, i - 2)]
    p1 = P[i - 1]
    p2 = P[i]
    p3 = P[min(len(P) - 1, i + 1)]
    span = (p2[0] - p1[0]) or 1.0
    f = (tt - p1[0]) / span
    t2 = f * f
    t3 = t2 * f

    def cr(k: int) -> float:
        a, b, c, d = p0[k], p1[k], p2[k], p3[k]
        return 0.5 * (2.0 * b + (-a + c) * f + (2.0 * a - 5.0 * b + 4.0 * c - d) * t2 + (-a + 3.0 * b - 3.0 * c + d) * t3)

    return cr(1), cr(2), cr(3)


def crown_section(kind: str, u: float) -> Tuple[float, float, float]:
    """1.0 `crownGeometry` 內部嘅 `profAt(u)`：側面剖面 + 頂部收圓。"""
    if u <= DOME_START:
        return profile_at(kind, u)
    p0 = profile_at(kind, DOME_START)
    f = (u - DOME_START) / (1.0 - DOME_START)
    k = 1.0 - f * f
    return p0[0] * k, p0[1] * k, p0[2]


def crown_height_at(u: float) -> float:
    """1.0 `crownGeometry` 內部嘅 Y(u)（單位：h 嘅比例，回傳 -0.5…+0.5）。"""
    if u <= DOME_START:
        return -0.5 + u * 1.02
    y_at_start = -0.5 + DOME_START * 1.02
    f = (u - DOME_START) / (1.0 - DOME_START)
    return y_at_start + (0.5 - y_at_start) * math.sin(f * math.pi / 2.0)


def crown_geometry(
    size: Tuple[float, float, float],
    kind: str = "cap",
    squish: float = 0.0,
    segs: int = 40,
    rings: int = 28,
) -> np.ndarray:
    """1.0 `crownGeometry()`：回傳 (M, 3) 頂點（同 1.0 完全一樣嘅次序）。

    注意：1.0 最後一圈（u = 1）半徑係 0，24 個點全部重疊，而且**冇三角形用到**，
    所以 1.0 個 geometry 根本冇呢批點（用頂點扇形封頂）。呢度照樣唔加，
    先至同 1.0 嘅網格一模一樣。
    """
    w, h, d = float(size[0]), float(size[1]), float(size[2])
    N = int(segs)
    ROWS = int(rings)
    out: List[Tuple[float, float, float]] = []
    for j in range(ROWS):
        u = j / ROWS
        y = crown_height_at(u) * h
        ka, kb, n = crown_section(kind, u)
        A = (w / 2.0) * ka
        Bz = (d / 2.0) * kb
        for i in range(N):
            th = (i / N) * math.pi * 2.0
            ca, sa = math.cos(th), math.sin(th)
            x = math.copysign(A * abs(ca) ** (2.0 / n), ca)
            z = math.copysign(Bz * abs(sa) ** (2.0 / n), sa)
            if squish:
                kk = squish * (u ** 0.7)
                x = x * (1.0 - 0.16 * kk) + kk * (w / 2.0) * 0.34
            out.append((x, y, z))
    # 頂點：跟最後一圈（u = (ROWS-1)/ROWS）嘅重心（1.0 v42 修正）
    last = (ROWS - 1) * N
    cx = sum(out[last + i][0] for i in range(N)) / N
    cz = sum(out[last + i][2] for i in range(N)) / N
    out.append((cx, h / 2.0, cz))
    # 帽口中心
    out.append((0.0, -h / 2.0, 0.0))
    return np.asarray(out, dtype=np.float64)


def brim_geometry(size: Tuple[float, float, float], segs: int = 40) -> np.ndarray:
    """1.0 `brimGeometry()`：帽簷（圓角矩形薄板，邊緣 0.25 cm 圓邊）。"""
    w, h, d = float(size[0]), float(size[1]), float(size[2])
    N = int(segs)
    rings = [
        (-h / 2.0, 0.94),
        (-h / 2.0 + h * 0.18, 1.0),
        (h / 2.0 - h * 0.18, 1.0),
        (h / 2.0, 0.94),
    ]
    out: List[Tuple[float, float, float]] = []
    for y, kk in rings:
        A = (w / 2.0) * kk
        Bz = (d / 2.0) * kk
        for i in range(N):
            th = (i / N) * math.pi * 2.0
            ca, sa = math.cos(th), math.sin(th)
            out.append(
                (
                    math.copysign(A * abs(ca) ** (2.0 / BRIM_N), ca),
                    y,
                    math.copysign(Bz * abs(sa) ** (2.0 / BRIM_N), sa),
                )
            )
    out.append((0.0, -h / 2.0, 0.0))
    out.append((0.0, h / 2.0, 0.0))
    return np.asarray(out, dtype=np.float64)


def skull_at(w: float, d: float, t: float) -> Tuple[float, float]:
    """1.0 `skullAt()`：頭骨喺高度比例 t 嘅半闊／半厚（cm）。"""
    P = _HEAD_PROFILE
    tt = min(1.0, max(0.0, float(t)))
    for i in range(1, len(P)):
        p0, p1 = P[i - 1], P[i]
        if tt <= p1[0]:
            f = (tt - p0[0]) / ((p1[0] - p0[0]) or 1.0)
            return (w / 2.0) * (p0[1] + (p1[1] - p0[1]) * f), (d / 2.0) * (p0[2] + (p1[2] - p0[2]) * f)
    return (w / 2.0) * P[-1][1], (d / 2.0) * P[-1][2]


def crown_top_at(pts: np.ndarray, x: float = 0.0, z: float = 0.0, radius: float = 2.2):
    """1.0 `crownTopAt()`：帽冠喺 (x, z) 附近嘅最高點 → (max_y, x, z)。"""
    r2 = radius * radius
    dx = pts[:, 0] - x
    dz = pts[:, 2] - z
    m = (dx * dx + dz * dz) <= r2
    if not np.any(m):
        return None
    sub = pts[m]
    k = int(np.argmax(sub[:, 1]))
    return float(sub[k, 1]), float(sub[k, 0]), float(sub[k, 2])


def crown_front_at(pts: np.ndarray, x: float, y_from: float, y_to: float, radius: float = 1.6):
    """1.0 `crownFrontAt()`：帽冠喺 (x, y_from…y_to) 最出嘅 z（帽章貼帽面）。"""
    m = (np.abs(pts[:, 0] - x) <= radius) & (pts[:, 1] >= y_from) & (pts[:, 1] <= y_to)
    if not np.any(m):
        return None
    return float(np.max(pts[m][:, 2]))
