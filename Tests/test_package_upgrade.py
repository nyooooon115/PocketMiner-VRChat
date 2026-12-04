"""Verify that Unity can distinguish changed assets on an in-place release upgrade."""
from pathlib import Path
import re
import tarfile

ROOT = Path(__file__).resolve().parents[1]


def versions():
    for package in (ROOT / "Release").glob("PocketMiner_v*.unitypackage"):
        match = re.fullmatch(r"PocketMiner_v(\d+(?:\.\d+)+)\.unitypackage", package.name)
        if match:
            yield tuple(map(int, match[1].split("."))), package


def editor_assets(package):
    files = {}
    with tarfile.open(package) as archive:
        for member in archive:
            if not member.name.endswith("/pathname"):
                continue
            path = archive.extractfile(member).read().decode()
            if not path.startswith("Assets/PocketMiner/Editor/") or not path.endswith((".cs", ".asmdef")):
                continue
            guid = member.name.split("/")[0]
            data = archive.getmember(guid + "/asset")
            files[path] = (guid, data.mtime, archive.extractfile(data).read())
    return files


def test_package_upgrade():
    (_, previous), (version, current) = sorted(versions())[-2:]
    old, new = editor_assets(previous), editor_assets(current)
    setup = "Assets/PocketMiner/Editor/PocketMinerAvatarSetup.cs"
    expected = "v" + ".".join(map(str, version))
    assert f'ProductVersion = "{expected}"'.encode() in new[setup][2]
    assert old[setup][2] != new[setup][2]
    for path, (guid, mtime, contents) in new.items():
        assert contents == (ROOT / path).read_bytes(), path
        assert mtime > 0, path
        if path in old:
            old_guid, old_mtime, old_contents = old[path]
            assert guid == old_guid, path
            if contents != old_contents:
                assert mtime > old_mtime, f"Unity upgrade timestamp did not advance for {path}"


if __name__ == "__main__":
    test_package_upgrade()
    print("Package upgrade metadata passed")
