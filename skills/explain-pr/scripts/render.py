"""Turn explain.md into explain.html beside it: one page a reader opens in any browser.

The page holds the Markdown as text and renders it in the browser, so explain.md stays the only source and the HTML
is made new from it on each run. The Markdown sits in a <script type="text/markdown"> block, so each "</script" in it
is escaped; otherwise it would end the block early. Usage: python3 render.py <path/to/explain.md> [--open]
"""
import html
import re
import subprocess
import sys
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent / "page.html"


def title_of(markdown: str) -> str:
    heading = re.search(r"^#\s+(.+)$", markdown, re.M)
    return heading.group(1).strip() if heading else "Explain PR"


def render(markdown: str, template: str) -> str:
    source = re.sub(r"</(script)", r"<\\/\1", markdown, flags=re.I)
    return template.replace("{{title}}", html.escape(title_of(markdown))).replace("{{source}}", source)


def open_in_browser(page: Path) -> bool:
    opener = {"darwin": ["open"], "win32": ["cmd", "/c", "start", ""]}.get(sys.platform, ["xdg-open"])
    try:
        return subprocess.run([*opener, str(page)], check=False, capture_output=True).returncode == 0
    except FileNotFoundError:
        return False


def main(argv: list[str]) -> int:
    args = [a for a in argv if a != "--open"]
    if len(args) != 1:
        print("usage: python3 render.py <path/to/explain.md> [--open]", file=sys.stderr)
        return 2
    source = Path(args[0])
    page = source.with_suffix(".html")
    page.write_text(render(source.read_text(), TEMPLATE.read_text()))
    print(page)
    if "--open" in argv and not open_in_browser(page):
        print(f"could not open a browser; open {page} by hand", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
