import argparse
from pathlib import Path

from .ingest import ingest


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="tender-requirement-extractor")
    commands = parser.add_subparsers(dest="command", required=True)

    p = commands.add_parser("ingest", help="extract text from the corpus PDFs")
    p.add_argument("--corpus", type=Path, default=Path("data/corpus"))
    p.add_argument("--manifest", type=Path, default=Path("data/manifest.csv"))
    p.add_argument("--out", type=Path, default=Path("data/text"))
    p.add_argument("--force", action="store_true", help="extract again even if up to date")

    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)

    if args.command == "ingest":
        results = ingest(args.corpus, args.manifest, args.out, force=args.force)
        for notice_id, status in results.items():
            print(f"{notice_id}  {status}")
