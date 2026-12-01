"""把 SCOUT 3D 官方徽章庫（`playerkousas-rgb/SCOUT3D` 的 `public/badges/`）同步入本 repo。

點解要有呢個 script：
  makemovie 出片時**只讀本地章圖**（`assets/scout3d/badges/`），
  咁其他人 clone 落嚟即刻可以用，唔需要上網、唔需要另裝 SCOUT3D。

用法：
    python scripts/sync_scout3d_badges.py
        由 GitHub 拉最新 SCOUT3D → 複製缺檔／更新過的 PNG → 重新產生 manifest.json

    python scripts/sync_scout3d_badges.py --from-dir D:\\SCOUT3D\\public\\badges
        用你本機已有的 SCOUT3D（唔上網）

    python scripts/sync_scout3d_badges.py --check
        只檢查有冇差異，唔寫入（CI 用；有差異 exit 1）

會寫入：
    assets/scout3d/badges/**.png        章圖
    assets/scout3d/badges/manifest.json 路徑 + bytes + sha256 + 來源 commit
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = REPO_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import scout3d_badges as B  # noqa: E402

DEFAULT_REPO = "https://github.com/playerkousas-rgb/SCOUT3D.git"
DEFAULT_SUBDIR = "public/badges"


def _clone_sparse(repo: str, subdir: str) -> tuple[Path, str]:
    tmp = Path(tempfile.mkdtemp(prefix="scout3d_badges_"))
    print(f"[sync-badges] 由 {repo} 取 {subdir} …")
    subprocess.run(
        ["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", repo, str(tmp)],
        check=True,
    )
    subprocess.run(["git", "sparse-checkout", "set", subdir], cwd=tmp, check=True)
    commit = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=tmp, check=True, capture_output=True, text=True
    ).stdout.strip()
    return tmp / subdir, commit


SRC_EXTS = (".png", ".webp")


def _norm_rel(path: Path, root: Path) -> str:
    """SCOUT3D 1.0 起改咗用 `.webp`；本 repo 一律存 `.png`，所以副檔名統一。"""
    return path.relative_to(root).with_suffix(".png").as_posix()


def _rgba_bytes(path: Path) -> bytes:
    """無論來源係 png 定 webp，都攤平成 RGBA 像素再比較，避免無謂嘅重新編碼 diff。"""
    from PIL import Image  # noqa: PLC0415

    with Image.open(path) as im:
        return im.convert("RGBA").tobytes()


def _load_sources(src_dir: Path) -> dict[str, Path]:
    found: dict[str, Path] = {}
    for p in sorted(src_dir.rglob("*")):
        if p.suffix.lower() in SRC_EXTS and p.is_file():
            found[_norm_rel(p, src_dir)] = p
    return found


def _write_png(src: Path, dst: Path) -> None:
    from PIL import Image  # noqa: PLC0415

    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".png":
        shutil.copy2(src, dst)
        return
    with Image.open(src) as im:
        im.convert("RGBA").save(dst, "PNG", optimize=True)


def _sync(src_dir: Path, *, check_only: bool) -> int:
    src_files = _load_sources(src_dir)
    added: list[str] = []
    updated: list[str] = []
    for rel, path in sorted(src_files.items()):
        dst = B.BADGE_DIR / rel
        if not dst.exists():
            added.append(rel)
            continue
        # 來源可能係 webp：用像素比較（同尺寸同像素＝唔使更新）
        try:
            if path.stat().st_size == dst.stat().st_size and B._sha256(dst) == B._sha256(path):
                continue
            if _rgba_bytes(path) != _rgba_bytes(dst):
                updated.append(rel)
        except Exception:
            updated.append(rel)

    local_only = sorted(
        {p.relative_to(B.BADGE_DIR).as_posix() for p in B.BADGE_DIR.rglob("*.png")} - set(src_files)
    )

    print(
        f"[sync-badges] SCOUT3D {len(src_files)} 個章 · 新檔 {len(added)} · 有更新 {len(updated)}"
        f" · 本地獨有 {len(local_only)}"
    )
    for rel in added[:10]:
        print(f"  + {rel}")
    if len(added) > 10:
        print(f"  … 另外 {len(added) - 10} 個新檔")
    for rel in updated[:10]:
        print(f"  ~ {rel}")
    for rel in local_only[:10]:
        print(f"  ? 本地有但 SCOUT3D 冇（保留，唔會刪）：{rel}")

    if check_only:
        return 1 if (added or updated) else 0
    if not added and not updated:
        print("[sync-badges] 已經係最新，冇需要更新。")
        return 0

    for rel, path in sorted(src_files.items()):
        dst = B.BADGE_DIR / rel
        if rel in added or rel in updated:
            _write_png(path, dst)
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="同步 SCOUT3D 官方徽章庫（只讀本地、離線可用）")
    ap.add_argument("--repo", default=DEFAULT_REPO, help="SCOUT3D git repo")
    ap.add_argument("--subdir", default=DEFAULT_SUBDIR, help="徽章目錄（repo 內）")
    ap.add_argument("--from-dir", help="改用本機已 clone 的 public/badges 目錄（唔上網）")
    ap.add_argument("--check", action="store_true", help="只檢查差異，唔寫入檔案")
    args = ap.parse_args(argv)

    tmp_root: Path | None = None
    if args.from_dir:
        src_dir = Path(args.from_dir).expanduser().resolve()
        commit = ""
        if not src_dir.is_dir():
            print(f"[sync-badges] ✗ 目錄唔存在：{src_dir}")
            return 2
    else:
        try:
            src_dir, commit = _clone_sparse(args.repo, args.subdir)
            tmp_root = src_dir.parent.parent
        except Exception as exc:
            print(f"[sync-badges] ✗ 拉唔到 SCOUT3D：{exc}")
            print("            你可以用本機已有的章庫：--from-dir D:\\SCOUT3D\\public\\badges")
            return 2

    old = B.load_manifest()
    rc = _sync(src_dir, check_only=args.check)
    if args.check:
        if tmp_root:
            shutil.rmtree(tmp_root, ignore_errors=True)
        return rc

    manifest = B.build_manifest(
        "playerkousas-rgb/SCOUT3D",
        args.subdir,
        commit or old.get("source_commit") or "unknown",
    )
    B.MANIFEST_PATH.write_text(
        __import__("json").dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(f"[sync-badges] ✓ manifest 已更新：{manifest['count']} 個章（commit {manifest['source_commit'][:8]}）")
    print("[sync-badges] 跟住可以跑：python src/check_badge_assets.py")
    if tmp_root:
        shutil.rmtree(tmp_root, ignore_errors=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
