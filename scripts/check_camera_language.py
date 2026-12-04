"""運鏡語言自檢（v3.13）。

    python scripts/check_camera_language.py

驗 7 件事（任何一項唔過都會 exit 1）：

1. `orbit` 寫 `deg:360` 真係行足一圈（前 → 側 → 後 → 側）；
2. `turntable` 只轉人、鏡頭完全唔動；
3. 舊 ID（`orbit_left` 等）仲識解析，而且唔再係 14°（而家 60°）；
4. 唔識嘅字眼（或者 `auto`）唔會亂動鏡頭；
5. AI 亂寫數值會夾返落安全範圍（deg ≤ 1080、fov 18–70…）；
6. 逐鏡 `turn` 會令角色轉足指定度數；
7. 片長鎖定（`target_sec`）真係剪到 ≤ 目標 ×1.05，`"fit_length": "warn"` 可以關。

呢個 script 唔會出片，幾秒跑完。
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
sys.path.insert(0, str(SRC))

import numpy as np  # noqa: E402

import scout3d_runner as runner  # noqa: E402
from engine3d import Camera3D, v3  # noqa: E402

FAILS: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    print(("  ✓ " if ok else "  ✗ ") + name + (f"  ({detail})" if detail else ""))
    if not ok:
        FAILS.append(name)


def make_cam() -> Camera3D:
    return Camera3D(pos=v3(0.0, 1.9, 7.0), target=v3(0.0, 1.4, 0.0), fov_deg=37.5)


def pos_at(move, u: float) -> np.ndarray:
    return np.array(runner._apply_camera_move(make_cam(), move, u, u * 4.0).pos, dtype=float)


def main() -> int:
    print("[check-camera] 1) orbit 360° 行足一圈")
    pts = {u: pos_at({"move": "orbit", "deg": 360, "ease": "linear"}, u) for u in (0.0, 0.25, 0.5, 0.75, 1.0)}
    check("起點喺正前方", abs(pts[0.0][2] - 7.0) < 0.01 and abs(pts[0.0][0]) < 0.01, f"z={pts[0.0][2]:.2f}")
    check("90° 去到側面", abs(pts[0.25][0] - 7.0) < 0.02, f"x={pts[0.25][0]:.2f}")
    check("180° 去到背面", abs(pts[0.5][2] + 7.0) < 0.02, f"z={pts[0.5][2]:.2f}")
    check("270° 去到另一側", abs(pts[0.75][0] + 7.0) < 0.02, f"x={pts[0.75][0]:.2f}")
    check("360° 返到起點", abs(pts[1.0][2] - 7.0) < 0.02 and abs(pts[1.0][0]) < 0.02)
    radius = [math.hypot(p[0], p[2]) for p in pts.values()]
    check("全程半徑不變（唔會愈轉愈遠）", max(radius) - min(radius) < 0.02, f"{min(radius):.2f}–{max(radius):.2f}")

    print("[check-camera] 2) turntable 只轉人")
    cam_positions = [pos_at("turntable_360", u) for u in (0.25, 0.5, 0.75)]
    check("鏡頭全程唔動", all(np.allclose(p, [0.0, 1.9, 7.0], atol=1e-6) for p in cam_positions))
    spins = [runner._camera_actor_spin("turntable_360", u) for u in (0.0, 0.25, 0.5, 0.75, 1.0)]
    check("角色轉足 0→90→180→270→360", all(abs(a - b) < 0.01 for a, b in zip(spins, (0, 90, 180, 270, 360))), str([round(s) for s in spins]))

    print("[check-camera] 3) 舊 ID 相容 ＋ 加大角度")
    mv = runner._camera_move_dict("orbit_left")
    check("orbit_left 仲識解析", bool(mv) and mv.get("move") == "orbit")
    check("orbit_left 已經唔係 14°", float(mv.get("deg", 0)) >= 45.0, f"deg={mv.get('deg')}")
    old = pos_at("orbit_left", 1.0)
    check("orbit_left 真係行到側面", abs(old[0] + 7.0 * math.sin(math.radians(60))) < 0.05, f"x={old[0]:.2f}")
    for key in ("push_in", "pull_out", "pan_left", "pan_right", "tilt_up", "crane_up", "low_angle", "handheld"):
        check(f"舊 ID {key} 照用", runner._camera_move_dict(key) is not None)

    print("[check-camera] 4) auto／亂寫唔會動鏡頭")
    base = np.array(make_cam().pos, dtype=float)
    for junk in (None, "auto", "", "亂寫嘅嘢", {}, {"move": ""}):
        p = np.array(runner._apply_camera_move(make_cam(), junk, 1.0, 4.0).pos, dtype=float)
        check(f"{junk!r} → 鏡頭不動", np.allclose(p, base, atol=1e-6))

    print("[check-camera] 5) 亂寫數值夾返安全範圍")
    wild = runner._norm_camera({"move": "orbit", "deg": 9999, "fov": 500, "dist": 999, "height": -3})
    check("deg 夾到 1080", wild.get("deg") == 1080.0, str(wild.get("deg")))
    check("fov 夾到 70", wild.get("fov") == 70.0, str(wild.get("fov")))
    check("dist 夾到 24", wild.get("dist") == 24.0, str(wild.get("dist")))
    check("height 夾到 0.2", wild.get("height") == 0.2, str(wild.get("height")))

    print("[check-camera] 6) 逐鏡 turn")
    check("turn 360 → 轉一圈", abs(runner._camera_turn_deg(360, 1.0) - 360.0) < 0.01)
    check("turn 180 → 轉半圈", abs(runner._camera_turn_deg(180, 1.0) - 180.0) < 0.01)
    check("turn 物件 linear 一半", abs(runner._camera_turn_deg({"deg": 360, "ease": "linear"}, 0.5) - 180.0) < 0.01)
    check("冇 turn → 唔轉", runner._camera_turn_deg(None, 1.0) == 0.0)

    print("[check-camera] 7) 片長鎖定")
    def make_spec(target: float, mode: str = "trim") -> dict:
        shots = [
            {
                "index": i,
                "duration": 3.0,
                "num_frames": 72,
                "start_frame": i * 72,
                "end_frame": i * 72 + 71,
                "narration": "今日天氣好好，我哋一齊去露營，帶齊裝備，仲有好多嘢食，真係好期待呢一次嘅旅程",
            }
            for i in range(7)
        ]
        return {"target_sec": target, "fit_length": mode, "voice": "zh-HK-HiuMaanNeural",
                "voice_rate": "+6%", "fps": 24, "shots": shots, "total_frames": 7 * 72}

    spec = make_spec(30)
    runner._fit_spec_to_target(spec)
    total = spec["total_frames"] / 24.0
    check("原本 ~63s 嘅旁白剪到 ≤ 31.5s", total <= 31.5, f"{total:.1f}s")
    check("剪完仍然有 ≥3 鏡", len(spec["shots"]) >= 3, f"{len(spec['shots'])} 鏡")
    check("幀數同鏡頭接得上", spec["shots"][-1]["end_frame"] + 1 == spec["total_frames"])

    spec_warn = make_spec(30, "warn")
    before = spec_warn["total_frames"]
    runner._fit_spec_to_target(spec_warn)
    check("fit_length=warn 唔會剪", spec_warn["total_frames"] == before and len(spec_warn["shots"]) == 7)

    print()
    if FAILS:
        print(f"[check-camera] ✗ {len(FAILS)} 項唔過：" + "、".join(FAILS))
        return 1
    print("[check-camera] ✓ 運鏡語言、360°、角色轉身、片長鎖定全部正常。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
