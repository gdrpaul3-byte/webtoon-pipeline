from __future__ import annotations
import argparse
import sys

from . import anchor, panels, compose


def _parse_only(s: str | None) -> list[int] | None:
    if not s:
        return None
    return [int(x) for x in s.split(",") if x.strip()]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="src.run", description="Webtoon pipeline")
    p.add_argument("stage", choices=["anchors", "panels", "compose", "all"])
    p.add_argument("--only", help="comma-separated panel ids (panels/compose only)")
    p.add_argument("--force", action="store_true", help="regenerate even if cached")
    args = p.parse_args(argv)
    only = _parse_only(args.only)

    if args.stage in ("anchors", "all"):
        anchor.generate_anchors(force=args.force)
    if args.stage in ("panels", "all"):
        panels.generate_panels(only=only, force=args.force)
    if args.stage in ("compose", "all"):
        compose.compose(only=only)
    return 0


if __name__ == "__main__":
    sys.exit(main())
