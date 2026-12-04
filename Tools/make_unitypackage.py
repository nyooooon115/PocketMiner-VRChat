import argparse
from datetime import datetime, timezone
import gzip
import hashlib
import io
import os
import re
import tarfile
import tempfile
from pathlib import Path

GUID_RE = re.compile(r"(?m)^guid:\s*([0-9a-f]{32})\s*$")

# A stable release time keeps rebuilds reproducible. Unity uses the extracted
# members' mtimes when deciding whether to reimport and recompile an upgrade.
RELEASE_VERSION = "4.4"
RELEASE_MTIME = int(datetime(2026, 12, 4, 13, 0, tzinfo=timezone.utc).timestamp())

SHIP_MODELS = {
    "Models/BoreTower.obj", "Models/WashPlant.obj", "Models/RelayArray.obj",
    "Models/PC/factory_v13_PC.fbx",
    "Models/PC/tablet_v5_PC.fbx",
    "Models/Quest/factory_v3_Quest.fbx",
    "Models/Quest/tablet_v5_Quest.fbx",
}

EXCLUDED_MATERIALS = {
    "Materials/digits_strip_half.png",
    "Materials/tablet_ui_v2.png",
    "Materials/ores/ore_lineup.png",
}

FORBIDDEN_FILENAMES = {".ds_store", "thumbs.db", "agents.md", "claude.md", "gemini.md"}


def is_shippable_file(rel_posix: str) -> bool:
    name_lower = rel_posix.rsplit("/", 1)[-1].lower()
    if name_lower in FORBIDDEN_FILENAMES or name_lower.endswith(".meta"):
        return False
    if "/.agents/" in f"/{rel_posix}/" or rel_posix.startswith(".agents/"):
        return False
    if rel_posix.startswith("Editor/") and (rel_posix.endswith(".cs") or rel_posix.endswith(".asmdef")):
        return True
    if rel_posix.startswith("Generated/Clips/") and re.search(
        r"_(?:Pride[^/]*|FeverFX_[^/]*|Wait30s|TabScreen_3)\.anim$", rel_posix
    ):
        return False
    if rel_posix.startswith("Generated/") and not rel_posix.endswith(".tmp"):
        return True
    if rel_posix.startswith("Audio/") and rel_posix.endswith(".wav"):
        return True
    if rel_posix.startswith("Icons/ore_") and rel_posix.endswith(".png") and rel_posix != "Icons/ore_icon_sheet.png":
        return True
    if rel_posix.startswith("Materials/") and rel_posix.endswith(".png") and rel_posix not in EXCLUDED_MATERIALS:
        return True
    if rel_posix in SHIP_MODELS:
        return True
    if rel_posix in {"README_JP.txt", "Editor/survey_catalog.json", "Editor/expeditions.json"}:
        return True
    return False


def synthesize_guid(asset_path: str) -> str:
    return hashlib.md5(asset_path.encode("utf-8")).hexdigest()


def synthesize_meta(asset_path: str, is_dir: bool) -> bytes:
    guid = synthesize_guid(asset_path)
    if is_dir:
        txt = (
            "fileFormatVersion: 2\n"
            f"guid: {guid}\n"
            "folderAsset: yes\n"
            "DefaultImporter:\n"
            "  externalObjects: {}\n"
            "  userData: \n"
            "  assetBundleName: \n"
            "  assetBundleVariant: \n"
        )
    else:
        txt = (
            "fileFormatVersion: 2\n"
            f"guid: {guid}\n"
            "DefaultImporter:\n"
            "  externalObjects: {}\n"
            "  userData: \n"
            "  assetBundleName: \n"
            "  assetBundleVariant: \n"
        )
    return txt.encode("utf-8")


def load_meta(fs_path: Path, asset_path: str, is_dir: bool):
    meta_path = Path(str(fs_path) + ".meta")
    if meta_path.is_file():
        raw = meta_path.read_bytes()
        text = raw.decode("utf-8", errors="replace")
        m = GUID_RE.search(text)
        if m:
            return m.group(1), raw
        raise ValueError(f"Invalid .meta without valid 32-hex guid: {meta_path}")
    raw = synthesize_meta(asset_path, is_dir)
    guid = GUID_RE.search(raw.decode("utf-8")).group(1)
    return guid, raw


def add_tar_bytes(tar: tarfile.TarFile, arcname: str, data: bytes) -> None:
    ti = tarfile.TarInfo(name=arcname)
    ti.size = len(data)
    ti.mode = 0o644
    ti.mtime = RELEASE_MTIME
    tar.addfile(ti, io.BytesIO(data))


def build_unitypackage(source_dir: Path, out_file: Path, prefix: str) -> None:
    prefix = prefix.strip("/").replace("\\", "/")
    if not source_dir.is_dir():
        raise FileNotFoundError(f"Source directory not found: {source_dir}")

    ship_files = []
    ship_dirs = {prefix}

    for p in sorted(source_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(source_dir).as_posix()
        if not is_shippable_file(rel):
            continue
        ship_files.append((p, rel))
        parts = rel.split("/")
        cur = prefix
        for d in parts[:-1]:
            cur = f"{cur}/{d}"
            ship_dirs.add(cur)

    if not ship_files:
        raise RuntimeError(f"No shippable files matched under {source_dir}")

    seen_guids = {}
    out_file.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".pm_pkg_", suffix=".tmp", dir=str(out_file.parent))
    os.close(fd)
    tmp_path = Path(tmp_name)

    dir_count = 0
    file_count = 0
    try:
        with open(tmp_path, "wb") as fh:
            # Critical: filename="" omits gzip FNAME header bit (header[3] & 0x08 == 0) for Unity compatibility
            with gzip.GzipFile(filename="", mode="wb", fileobj=fh, mtime=0) as gz:
                with tarfile.open(fileobj=gz, mode="w") as tar:
                    for asset_dir in sorted(ship_dirs):
                        rel_dir = "" if asset_dir == prefix else asset_dir[len(prefix) + 1 :]
                        fs_dir = source_dir if not rel_dir else source_dir / rel_dir
                        guid, meta_bytes = load_meta(fs_dir, asset_dir, is_dir=True)
                        if guid in seen_guids:
                            raise RuntimeError(f"Duplicate GUID {guid}: {seen_guids[guid]} vs {asset_dir}")
                        seen_guids[guid] = asset_dir
                        add_tar_bytes(tar, f"{guid}/pathname", asset_dir.encode("utf-8"))
                        add_tar_bytes(tar, f"{guid}/asset.meta", meta_bytes)
                        dir_count += 1

                    for fs_file, rel in ship_files:
                        asset_path = f"{prefix}/{rel}"
                        guid, meta_bytes = load_meta(fs_file, asset_path, is_dir=False)
                        if guid in seen_guids:
                            raise RuntimeError(f"Duplicate GUID {guid}: {seen_guids[guid]} vs {asset_path}")
                        seen_guids[guid] = asset_path
                        add_tar_bytes(tar, f"{guid}/pathname", asset_path.encode("utf-8"))
                        add_tar_bytes(tar, f"{guid}/asset.meta", meta_bytes)
                        add_tar_bytes(tar, f"{guid}/asset", fs_file.read_bytes())
                        file_count += 1

        header = tmp_path.read_bytes()[:10]
        if len(header) < 4 or (header[3] & 0x08) != 0:
            raise RuntimeError(f"Gzip header check failed! header[3]=0x{header[3]:02x}")

        os.replace(tmp_path, out_file)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink()
        raise

    sha256 = hashlib.sha256(out_file.read_bytes()).hexdigest()
    size_bytes = out_file.stat().st_size
    print(f"Built: {out_file}")
    print(f"Entries: {dir_count} folders + {file_count} files = {dir_count + file_count} items (0 dup GUIDs)")
    print(f"Gzip flag: 0x{header[3]:02x} (FNAME=0 OK)")
    print(f"Size: {size_bytes:,} bytes ({size_bytes / (1024 * 1024):.2f} MiB)")
    print(f"SHA256: {sha256}")


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description="Build clean PocketMiner .unitypackage")
    parser.add_argument("--source", type=Path, default=repo_root / "Assets" / "PocketMiner")
    parser.add_argument("--out", type=Path, default=repo_root / "Release" / f"PocketMiner_v{RELEASE_VERSION}.unitypackage")
    parser.add_argument("--prefix", type=str, default="Assets/PocketMiner")
    args = parser.parse_args()
    build_unitypackage(args.source, args.out, args.prefix)


if __name__ == "__main__":
    main()
