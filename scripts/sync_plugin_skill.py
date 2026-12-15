"""Copy the canonical bundled skill into the Codex plugin or check for drift."""

from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
SKILL = "aspose-pdf-cloud-mcp"
SOURCE = ROOT / "src" / "aspose_pdf_cloud_mcp" / "resources" / "skills" / SKILL
TARGET = ROOT / "plugins" / "aspose-pdf-cloud" / "skills" / SKILL


def skill_files(directory: Path) -> set[Path]:
    return {
        path.relative_to(directory) for path in directory.rglob("*") if path.is_file()
    }


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source_files = skill_files(SOURCE)
    if Path("SKILL.md") not in source_files:
        parser.exit(1, f"Missing canonical skill: {SOURCE}\n")
    extra = skill_files(TARGET) - source_files
    if extra:
        paths = ", ".join(path.as_posix() for path in sorted(extra))
        parser.exit(1, f"Remove obsolete plugin skill files: {paths}\n")
    for relative in sorted(source_files):
        source = SOURCE / relative
        target = TARGET / relative
        if args.check:
            if not target.is_file() or source.read_bytes() != target.read_bytes():
                parser.exit(
                    1, f"Plugin skill differs: {relative}. Run {Path(__file__).name}.\n"
                )
        else:
            target.parent.mkdir(parents=True, exist_ok=True)
            copyfile(source, target)


if __name__ == "__main__":
    main()
