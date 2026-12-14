"""Pack and verify the Phase 05A handoff using a narrow list of local artifacts."""

import hashlib
import json
from zipfile import ZIP_DEFLATED, ZipFile

from scripts.build_phase05a_preview import APP, DOCS, ROOT

OUTPUT = ROOT / "evidence/phase05a"
ARCHIVE = OUTPUT / "PHASE_05A_EVIDENCE.zip"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    docs = sorted(DOCS.glob("PHASE_05A*")) + [DOCS / "PHASE_05B_DEVELOPMENT_PLAN.md"]
    browser = json.loads((OUTPUT / "browser-verification.json").read_text(encoding="utf8"))
    assert len(docs) == 19 and len(browser["screenshots"]) == 13
    assert not browser["errors"] and not browser["remote_requests"]
    records = [
        *browser["screenshots"],
        "browser-verification.json",
        "static-verification.json",
        "regression.log",
    ]
    evidence = [OUTPUT / name for name in records]
    assert "229 passed" in (OUTPUT / "regression.log").read_text(encoding="utf-8-sig")
    scripts = [
        ROOT / "scripts" / name
        for name in (
            "build_phase05a_preview.py",
            "check_phase05a.py",
            "capture_phase05a_preview.py",
            "capture_phase04_console.py",
            "package_phase05a_evidence.py",
        )
    ]
    governance = [
        ROOT / path
        for path in (
            "PROJECT_STATUS.md",
            "AI_HANDOFF.md",
            "TASK_BACKLOG.md",
            "DECISIONS_LOG.md",
            "reports/REMAINING_BLOCKERS.md",
            "reports/phase03d5/RESEARCH_REQUIREMENTS_TRACEABILITY.csv",
        )
    ]
    assets = [path for path in APP.rglob("*") if path.is_file()]
    manifest = {}
    staging = ARCHIVE.with_suffix(".zip.tmp")
    with ZipFile(staging, "w", compression=ZIP_DEFLATED, compresslevel=9) as archive:
        for path in sorted([*docs, *assets, *scripts, *evidence, *governance]):
            name = path.relative_to(ROOT).as_posix()
            data = path.read_bytes()
            archive.writestr(name, data)
            manifest[name] = digest(data)
        archive.writestr("SHA256SUMS.json", json.dumps(manifest, indent=2) + "\n")
    with ZipFile(staging) as archive:
        assert archive.testzip() is None
        recorded = json.loads(archive.read("SHA256SUMS.json"))
        assert set(archive.namelist()) == set(recorded) | {"SHA256SUMS.json"}
        assert all(digest(archive.read(name)) == value for name, value in recorded.items())
    staging.replace(ARCHIVE)
    checksum = digest(ARCHIVE.read_bytes())
    ARCHIVE.with_suffix(".sha256").write_text(
        f"{checksum}  {ARCHIVE.name}\n", encoding="ascii", newline="\n"
    )
    print(f"{len(manifest)} files verified (CRC and SHA-256). ZIP: {checksum}")


if __name__ == "__main__":
    main()
