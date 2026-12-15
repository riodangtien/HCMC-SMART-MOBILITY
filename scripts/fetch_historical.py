"""Download and verify the historical Phase 03 artifacts into outputs/historical.

The archive is published as a GitHub Release asset. Every file is checked against
datasets/metadata/historical-phase03-v1.sha256 before the target folder is replaced.
"""

import argparse
import hashlib
import shutil
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = "historical-phase03-v1"
ASSET = "hcmc-historical-phase03-v1.tar.gz"
URL = f"https://github.com/riodangtien/HCMC-SMART-MOBILITY/releases/download/{TAG}/{ASSET}"
ARCHIVE_SHA256 = "ffc45f5ad0ba139840a641d14425ec11f9a028cccd4006bacfb4a177eeccf6eb"
SUMS = ROOT / "datasets/metadata/historical-phase03-v1.sha256"
TARGET = ROOT / "outputs/historical"


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def expected_files() -> dict[str, str]:
    rows = (line.split(maxsplit=1) for line in SUMS.read_text(encoding="utf-8").splitlines())
    return {name.strip(): sha for sha, name in rows}


def verify_tree(folder: Path, expected: dict[str, str]) -> list[str]:
    problems = [name for name, sha in expected.items() if not (folder / name).is_file()]
    problems += [
        name
        for name, sha in expected.items()
        if (folder / name).is_file() and digest(folder / name) != sha
    ]
    return problems


def fetch(archive: Path | None, target: Path) -> None:
    expected = expected_files()
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if archive is None:
            archive = work / ASSET
            print(f"Downloading {URL}")
            with urllib.request.urlopen(URL, timeout=120) as response, archive.open("wb") as out:
                shutil.copyfileobj(response, out)
        actual = digest(archive)
        if actual != ARCHIVE_SHA256:
            raise SystemExit(f"ARCHIVE_SHA256_MISMATCH: {actual}")
        staging = work / "extract"
        with tarfile.open(archive, "r:gz") as tar:
            names = {m.name for m in tar.getmembers() if m.isfile()}
            if names != set(expected):
                raise SystemExit("ARCHIVE_MEMBERS_MISMATCH")
            tar.extractall(staging, filter="data")
        problems = verify_tree(staging, expected)
        if problems:
            raise SystemExit(f"FILE_SHA256_MISMATCH: {problems[:5]}")
        if target.exists():
            shutil.rmtree(target)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(staging, target)
    print(f"OK: {len(expected)} files verified in {target}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, help="use a local copy of the release asset")
    parser.add_argument("--target", type=Path, default=TARGET)
    parser.add_argument("--verify-only", action="store_true", help="check an existing folder")
    args = parser.parse_args()
    if args.verify_only:
        problems = verify_tree(args.target, expected_files())
        print("OK" if not problems else f"MISMATCH: {problems[:5]}")
        return 1 if problems else 0
    fetch(args.archive, args.target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
