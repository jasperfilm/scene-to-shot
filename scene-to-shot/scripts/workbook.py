"""Render selected blank production forms to stdout. Redirection is optional."""

import argparse
from pathlib import Path

FORMS = {
    "write": ("project", "structure", "character", "diagnosis", "series"),
    "shoot": ("project", "rehearsal", "shots", "camera", "day", "budget", "edit"),
    "doc": ("project", "documentary", "shots", "edit"),
    "study": ("note", "theory", "history", "compare"),
}


def main():
    parser = argparse.ArgumentParser(
        description="把工作表合成 Markdown，默认打印到终端。"
    )
    parser.add_argument("mode", choices=[*FORMS, "all"])
    args = parser.parse_args()
    ids = FORMS.get(args.mode) or tuple(
        dict.fromkeys(x for group in FORMS.values() for x in group)
    )
    root = Path(__file__).resolve().parents[1] / "templates"
    pages = [(root / f"{name}.md").read_text(encoding="utf-8").strip() for name in ids]
    print("\n\n---\n\n".join(pages))


if __name__ == "__main__":
    main()
