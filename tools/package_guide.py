"""Create a portable offline guide with its cited notes, evidence and restore scripts."""
from pathlib import Path
import subprocess
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "exports/agent-memory-guide.zip"


def main():
    ARCHIVE.parent.mkdir(exist_ok=True)
    listed = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "guide", "catalog", "experiments", "research", "tools"],
        cwd=ROOT,
    )
    paths = sorted(p.decode() for p in listed.split(b"\0") if p)
    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as archive:
        for name in paths:
            # Fixed metadata keeps the snapshot identical across rebuilds.
            info = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (ROOT / name).read_bytes())
    print(ARCHIVE, len(paths), "files")


if __name__ == "__main__":
    main()
