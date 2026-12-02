"""Create a neutral area brief inside a selected project."""

import argparse
from pathlib import Path
import re
import stat


SLUG = re.compile(r"[a-z0-9][a-z0-9-]{0,63}")
RESERVED = {"con", "prn", "aux", "nul"} | {
    f"{prefix}{index}" for prefix in ("com", "lpt") for index in range(1, 10)
}
SUBDIRECTORIES = ("references", "layout", "playtests")

BRIEF = """# Area {area}

## Brief

- Player goal
- Playable bounds and any backdrop
- Target engines, devices, and budgets
- World origin, axes, units, and elevation datum
- Walking route, driving route, and restricted access
- Key landmarks and mission anchors

## Reference and layout

Record dated sources, rights, and file locations in references/. Record anchor
positions, estimated dimensions, and any runtime offsets in layout/. For matched
views, keep the camera position, orientation, field of view, and aspect ratio.

## Review

| Stage | Status | Evidence |
| --- | --- | --- |
| Reference and registration | Pending | |
| Blockout and access | Pending | |
| Greybox lock | Pending | |
| Art, lighting, and import | Pending | |
| Continuous walking and driving checks | Pending | |
| Playable or packaged review | Pending | |

Save the build identity, test settings, traces and verdicts in playtests/.
"""


def plain_directory_exists(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    reparse = getattr(info, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    if reparse or not stat.S_ISDIR(info.st_mode):
        raise OSError(f"Expected a plain directory at {path}")
    return True


def scaffold(project: Path, slug: str, dry_run: bool) -> None:
    project = project.resolve(strict=True)
    if not project.is_dir():
        raise OSError(f"Project root must be a directory: {project}")

    docs = project / "docs"
    areas = docs / "areas"
    target = areas / slug
    plain_directory_exists(docs)
    plain_directory_exists(areas)
    if plain_directory_exists(target):
        raise FileExistsError(f"Area already exists: {target}")

    files = (target / "AREA.md", *(target / name for name in SUBDIRECTORIES))
    if dry_run:
        for path in files:
            print(path)
        return

    docs.mkdir(exist_ok=True)
    plain_directory_exists(docs)
    areas.mkdir(exist_ok=True)
    plain_directory_exists(areas)
    target.mkdir()
    with files[0].open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(BRIEF.format(area=slug))
    for directory in files[1:]:
        directory.mkdir()
    print(f"Created {target / 'AREA.md'}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path, help="existing project directory")
    parser.add_argument("--area", required=True, help="lowercase area slug")
    parser.add_argument("--dry-run", action="store_true", help="print the planned paths")
    args = parser.parse_args()
    if not SLUG.fullmatch(args.area) or args.area in RESERVED:
        parser.error("area must be a lowercase slug of up to 64 letters, digits, or dashes")
    try:
        scaffold(args.project_root, args.area, args.dry_run)
    except OSError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
