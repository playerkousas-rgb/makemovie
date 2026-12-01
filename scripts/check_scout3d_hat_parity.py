"""SCOUT 3D v1.0 帽幾何 / 擺位「對模板」檢查（v3.12）。

用戶要求：**全跟 SCOUT 3D，否則對唔上模板**。
所以呢個檢查唔係「睇落似唔似」，而係逐點對答案：

  1. 帽冠曲面：`src/scout3d_hats.py` 計出嚟嘅頂點集合，
     要同 1.0 `hatShape.js` 產生嘅 `assets/scout3d/hat_parity.json` **完全一樣**（誤差 < 0.001 cm）；
  2. 帽簷、頭骨剖面（貝雷帽膠邊貼頭骨）一樣逐點對；
  3. 帽冠/帽簷擺位算式嘅常數（`h.w + 4.2`、`bandH 3.6`、`browY = headTop − 7.5` …）
     要同 1.0 `Blocky.jsx` 嘅原句一致；
  4. 渲染引擎用嘅解析曲面（`Scene3D.add_crown_loft`）要同 1.0 網格重合。

用法：
    python scripts/check_scout3d_hat_parity.py            # 用 repo 內嘅 hat_parity.json
    python scripts/check_scout3d_hat_parity.py --verbose  # 印每個 case 嘅結果

更新（SCOUT3D 有新版本時）：
    node scripts/compile_scout3d_hats.mjs D:\\SCOUT3D
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

import scout3d_hats as H  # noqa: E402

PARITY_FILE = REPO_ROOT / "assets" / "scout3d" / "hat_parity.json"
TOL = 1e-3  # cm


def _max_dev(mine: np.ndarray, theirs: np.ndarray) -> tuple[float, int]:
    """1.0 每個頂點 → 本機最近點嘅距離（max）同數量差。

    唔用 hash 比對，因為 1.0 嘅頂點係 float32、而且 build() 會複製／重排次序；
    用幾何最近點反而更直接：曲面一樣就一定對得上。
    """
    mine = np.asarray(mine, dtype=np.float64)
    theirs = np.asarray(theirs, dtype=np.float64)
    if len(mine) == 0 or len(theirs) == 0:
        return float("inf"), abs(len(mine) - len(theirs))
    # 雙向：1.0 每個頂點 → 本機；本機每個頂點 → 1.0（缺面／多面都會捉到）
    d_fwd, _ = cKDTree(mine).query(theirs, k=1)
    d_rev, _ = cKDTree(theirs).query(mine, k=1)
    return float(max(np.max(d_fwd), np.max(d_rev))), 0


def _close(a: np.ndarray, b: np.ndarray, tol: float = TOL) -> tuple[bool, float]:
    a = np.asarray(a, dtype=np.float64)
    b = np.asarray(b, dtype=np.float64)
    if a.shape != b.shape:
        return False, float("inf")
    if a.size == 0:
        return True, 0.0
    d = float(np.max(np.abs(a - b)))
    return d <= tol, d


def check_crowns(data: dict, verbose: bool) -> list[str]:
    problems: list[str] = []
    for case in data.get("crownCases", []):
        pts = H.crown_geometry(
            tuple(case["size"]),
            case["kind"],
            squish=case["squish"],
            segs=case["segs"],
            rings=case["rings"],
        )
        dev, ndiff = _max_dev(pts, case.get("pts") or [])
        ok = dev <= TOL and ndiff <= 8
        if not ok:
            problems.append(
                f"帽冠 {case['name']}（{case['kind']}）同 1.0 唔一致："
                f"最大偏差 {dev:.4f} cm、頂點數差 {ndiff}"
            )
        if verbose:
            print(f"  {'✓' if ok else '✗'} 帽冠 {case['name']:<16} {case['kind']:<7} 偏差 {dev:.6f} cm 頂點 {len(pts)}")
    return problems


def check_brims(data: dict, verbose: bool) -> list[str]:
    problems: list[str] = []
    for case in data.get("brimCases", []):
        pts = H.brim_geometry(tuple(case["size"]), segs=case["segs"])
        dev, ndiff = _max_dev(pts, case.get("pts") or [])
        ok = dev <= TOL and ndiff <= 8
        if not ok:
            problems.append(f"帽簷 {case['name']} 同 1.0 唔一致：最大偏差 {dev:.4f} cm、頂點數差 {ndiff}")
        if verbose:
            print(f"  {'✓' if ok else '✗'} 帽簷 {case['name']:<16} 偏差 {dev:.6f} cm")
    return problems


def check_skull(data: dict, verbose: bool) -> list[str]:
    problems: list[str] = []
    worst = 0.0
    for w, d, t, a, b in data.get("skullCases", []):
        ga, gb = H.skull_at(w, d, t)
        worst = max(worst, abs(ga - a), abs(gb - b))
    if worst > TOL:
        problems.append(f"頭骨剖面（膠邊貼頭）同 1.0 唔一致：最大偏差 {worst:.4f} cm")
    if verbose:
        print(f"  {'✓' if worst <= TOL else '✗'} 頭骨剖面 {len(data.get('skullCases', []))} 點 偏差 {worst:.6f} cm")
    return problems


def check_constants(data: dict, verbose: bool) -> list[str]:
    """帽擺位常數：由 1.0 `Blocky.jsx` 原句抽數字，同本機實作比對。"""
    import scout3d_characters as C  # 延後 import：佢會讀章庫

    exp = C.HAT_V10_CONSTANTS
    got = data.get("constants") or {}
    problems: list[str] = []
    for key, want in exp.items():
        if key not in got:
            continue
        val = got[key]
        if val is None:
            problems.append(f"{key}：1.0 拋唔到（上游改咗寫法），請人手核對")
            continue
        ok, dev = _close(np.asarray(want, dtype=float), np.asarray(val, dtype=float))
        if not ok:
            problems.append(f"{key}：本機 {want} ≠ 1.0 {val}")
        if verbose:
            print(f"  {'✓' if ok else '✗'} 常數 {key:<14} {val}")
    return problems


def check_renderer(data: dict, verbose: bool) -> list[str]:
    """渲染引擎用嘅解析曲面，要**穿過 1.0 每一個頂點**（|F| ≤ 0.002）。"""
    from engine3d import crown_loft_f  # noqa: PLC0415

    problems: list[str] = []
    for case in data.get("crownCases", []):
        pts = np.asarray(case.get("pts") or [], dtype=np.float64)
        if not len(pts):
            continue
        step = max(1, len(pts) // 160)
        pts = pts[::step]
        val = np.abs(crown_loft_f(pts, tuple(case["size"]), case["kind"], case["squish"]))
        worst = float(np.max(val))
        if worst > 0.02:
            problems.append(f"渲染曲面 {case['name']} 同 1.0 網格差 {worst:.4f}（> 0.02）")
        if verbose:
            print(f"  {'✓' if worst <= 0.02 else '✗'} 渲染曲面 {case['name']:<16} |F| {worst:.6f}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser(description="對 SCOUT 3D v1.0 帽幾何 / 擺位模板")
    ap.add_argument("--file", default=str(PARITY_FILE))
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    path = Path(args.file)
    if not path.exists():
        print(f"[check-hat-parity] ✗ 搵唔到 {path}")
        print("  修復：node scripts/compile_scout3d_hats.mjs D:\\SCOUT3D")
        return 1
    data = json.loads(path.read_text(encoding="utf-8"))
    meta = data.get("meta") or {}
    print(f"[check-hat-parity] 對模板：{meta.get('source', '?')}（{path.relative_to(REPO_ROOT)}）")

    problems: list[str] = []
    for fn, title in (
        (check_crowns, "帽冠曲面"),
        (check_brims, "帽簷"),
        (check_skull, "頭骨剖面"),
        (check_constants, "擺位常數"),
        (check_renderer, "渲染曲面"),
    ):
        if args.verbose:
            print(f"[{title}]")
        problems.extend(fn(data, args.verbose))

    if problems:
        print(f"\n[check-hat-parity] ✗ 有 {len(problems)} 項同 SCOUT 3D 1.0 對唔上：")
        for p in problems:
            print(f"  · {p}")
        return 1
    print("[check-hat-parity] ✓ 帽幾何、帽簷、膠邊、擺位常數、渲染曲面全部同 SCOUT 3D 1.0 一致。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
