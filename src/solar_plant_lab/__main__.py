"""
File: __main__.py
Creator: Fatemehsadat Mortazavi
Purpose: Command line entry point for the course archive.

Educational implementation; see docs/ for assumptions and provenance.
"""

import argparse
from .catalog import CHAPTERS
from .runner import run_chapter


def main():
    """Parse command-line options and run the requested studies."""
    parser = argparse.ArgumentParser(description="Solar Plant Lab course archive")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--chapter", type=int, choices=sorted(CHAPTERS))
    group.add_argument("--all", action="store_true")
    group.add_argument("--list", action="store_true")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()
    if args.list:
        for i, (_, title, status) in CHAPTERS.items():
            print(f"{i:02d} {title} [{status}]")
    elif args.all:
        for i in CHAPTERS:
            run_chapter(i, args.output)
    else:
        run_chapter(args.chapter, args.output)


if __name__ == "__main__":
    main()
