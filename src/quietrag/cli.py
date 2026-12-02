import argparse
import sys

from . import __version__
from .engine import build_index, search


def main(argv=None):
    ap = argparse.ArgumentParser(prog="rag", description="Local search over your md/txt notes. No network.")
    ap.add_argument("--version", action="version", version=__version__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_idx = sub.add_parser("index", help="index a folder of .md/.txt files")
    p_idx.add_argument("folder")

    p_ask = sub.add_parser("ask", help="find passages relevant to a question")
    p_ask.add_argument("question")
    p_ask.add_argument("--dir", default=".", help="indexed folder (default: current folder)")
    p_ask.add_argument("--top", type=int, default=3, help="number of results (default 3)")

    args = ap.parse_args(argv)
    if args.cmd == "index":
        skipped = []
        files, chunks = build_index(args.folder, skipped)
        print(f"Indexed {files} files, {chunks} passages.")
        if skipped:
            print(f"Skipped {len(skipped)} file(s) that are not UTF-8 text: " + ", ".join(skipped[:5]))
        return 0
    results = search(args.dir, args.question, args.top)
    if not results:
        print("No matching passages.")
        return 1
    for i, (score, c) in enumerate(results, 1):
        snippet = c["text"].replace("\n", " ")
        if len(snippet) > 300:
            snippet = snippet[:300] + "..."
        print(f"[{i}] {c['file']}:{c['line']}  (score {score:.2f})")
        print(f"    {snippet}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
