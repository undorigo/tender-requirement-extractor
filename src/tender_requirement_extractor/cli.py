import argparse
import sys
from pathlib import Path

from .convert_table import convert_table
from .ingest import ingest
from .validate import validate_file


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tender-requirement-extractor")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("ingest", help="extract text from the corpus PDFs")
    p.add_argument("--corpus", type=Path, default=Path("data/corpus"))
    p.add_argument("--manifest", type=Path, default=Path("data/manifest.csv"))
    p.add_argument("--out", type=Path, default=Path("data/text"))
    p.add_argument("--force", action="store_true", help="extract again even if up to date")

    p = commands.add_parser("validate", help="check requirements files against the schema and the text")
    p.add_argument("files", type=Path, nargs="+", help="e.g. data/gold/751894-2026.jsonl")
    p.add_argument("--text", type=Path, default=Path("data/text"))

    p = commands.add_parser("convert-table", help="write a buyer's requirement table as a gold-file draft")
    p.add_argument("notice_id", help="e.g. 754630-2026")
    p.add_argument("--corpus", type=Path, default=Path("data/corpus"))
    p.add_argument("--manifest", type=Path, default=Path("data/manifest.csv"))
    p.add_argument("--out", type=Path, default=Path("data/gold"))
    p.add_argument("--force", action="store_true", help="overwrite an existing gold file")

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    if args.command == "ingest":
        results = ingest(args.corpus, args.manifest, args.out, force=args.force)
        for notice_id, status in results.items():
            print(f"{notice_id}  {status}")

    elif args.command == "convert-table":
        out_path, count, skipped = convert_table(args.notice_id, args.corpus, args.manifest, args.out, force=args.force)
        print(f"{out_path}  {count} requirements")
        if skipped:
            print(f"skipped, no level letter: {', '.join(skipped)}")

    elif args.command == "validate":
        failed = False
        for path in args.files:
            problems = validate_file(path, args.text)
            print(f"{path}  {'ok' if not problems else f'{len(problems)} problem(s)'}")
            for problem in problems:
                print(f"  {problem}")
            failed = failed or bool(problems)
        sys.exit(1 if failed else 0)  # exit code 1 tells scripts that something is wrong
