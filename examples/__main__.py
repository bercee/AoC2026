"""``python3 -m examples [topic ...]`` runs the examples (all topics by default)."""
import importlib
import sys

from . import TOPICS


def main(argv: list[str]) -> int:
    if "--list" in argv:
        print("\n".join(TOPICS))
        return 0
    names = argv or TOPICS
    unknown = [n for n in names if n not in TOPICS]
    if unknown:
        print(f"Unknown topic(s): {', '.join(unknown)}. Use --list to see the valid names.", file=sys.stderr)
        return 1
    for name in names:
        print(f"\n{'=' * 10} {name} {'=' * 10}")
        importlib.import_module(f"examples.{name}").main()
    print("\nAll demos ran and every assert passed.")
    return 0


raise SystemExit(main(sys.argv[1:]))
