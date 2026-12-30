"""Build the documentation, check the rendered pages and take screenshots.

Run from the repository root::

    mise exec -- uv run --no-sync python \
        .claude/skills/documentation/scripts/check_docs.py \
        [--out DIR] [docs/page.md ...]

All pages are checked; only the named pages are photographed. The exit code
is 1 if anything was found.
"""

import argparse
import re
import subprocess
import sys
import tempfile
import threading
from collections.abc import Sequence
from functools import partial
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DOCS = ROOT / 'docs'
SITE = ROOT / 'site'

ANSI = re.compile(r'\x1b\[[0-9;]*m')
BUILD_PROBLEM = re.compile(
    r'warning|error|could not|[1-9]\d* issues? found', re.IGNORECASE
)
NAV_PAGE = re.compile(r'^ *- (?:[^#\n]*: )?(\S+\.md)$', re.MULTILINE)
# Source syntax that should not survive in the text of a rendered page.
LEFTOVERS = {
    'snippet that was not included': re.compile(r'--8<--'),
    'list without a blank line before it': re.compile(r'\n(?:[-*]|1\.) '),
    'code fence': re.compile(r'```'),
    'link that was not rendered': re.compile(r'\]\('),
}
VOID_TAGS = frozenset({'br', 'hr', 'img', 'input', 'link', 'meta', 'wbr'})


class Article(HTMLParser):
    """Collect the text of a page's article and its links without content."""

    def __init__(self) -> None:
        """Start outside the article."""
        super().__init__()
        self.text = ''
        self.empty_links: list[str] = []
        self._stack: list[str] = []
        self._link: str | None = None

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        """Enter an element; anything inside a link counts as its content."""
        self._link = dict(attrs).get('href') if tag == 'a' else None
        if tag not in VOID_TAGS:
            self._stack.append(tag)

    def handle_endtag(self, tag: str) -> None:
        """Leave the innermost element."""
        # Anchors within the page, such as line numbers, have no text.
        link = self._link or '#'
        if not link.startswith('#') and 'article' in self._stack:
            self.empty_links.append(link)
        self._link = None
        if tag not in VOID_TAGS and self._stack:
            self._stack.pop()

    def handle_data(self, data: str) -> None:
        """Add text outside code."""
        self._link = None
        if 'article' in self._stack and not {'code', 'pre'} & {*self._stack}:
            self.text += data


def build() -> list[str]:
    """Run `mise run docs` and return its problems."""
    result = subprocess.run(
        ['mise', 'run', 'docs'],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=120,
    )
    output = ANSI.sub('', result.stdout + result.stderr)
    sys.stdout.write(output)
    if result.returncode != 0:
        return [f'build: failed with exit code {result.returncode}']
    return [
        f'build: {line.strip()}'
        for line in output.splitlines()
        if BUILD_PROBLEM.search(line)
    ]


def rendered(page: Path) -> Path:
    """Return the HTML file of a Markdown page."""
    relative = page.relative_to(DOCS)
    if page.stem == 'index':
        return SITE / relative.with_suffix('.html')
    return SITE / relative.with_suffix('') / 'index.html'


def check_navigation(pages: Sequence[Path]) -> list[str]:
    """Compare the pages in docs/ with the navigation."""
    config = (ROOT / 'mkdocs.yml').read_text(encoding='utf-8')
    listed = set(NAV_PAGE.findall(config))
    present = {page.relative_to(DOCS).as_posix() for page in pages}
    return [
        *(f'{name}: not in nav' for name in sorted(present - listed)),
        *(f'{name}: in nav, but missing' for name in sorted(listed - present)),
    ]


def check_page(page: Path) -> list[str]:
    """Check one rendered page."""
    name = page.relative_to(DOCS).as_posix()
    html = rendered(page)
    if not html.is_file():
        return [f'{name}: was not rendered']
    article = Article()
    article.feed(html.read_text(encoding='utf-8'))
    problems = [
        f'{name}: {problem}: {snippet(article.text, found.start())!r}'
        for problem, pattern in LEFTOVERS.items()
        for found in pattern.finditer(article.text)
    ]
    return problems + [
        f'{name}: link without text to {link}' for link in article.empty_links
    ]


def snippet(text: str, start: int) -> str:
    """Return a short piece of text around a position."""
    return ' '.join(text[max(0, start - 20) : start + 40].split())


class QuietHandler(SimpleHTTPRequestHandler):
    """Serve files without logging the requests."""

    def log_message(self, *_args: object) -> None:
        """Discard the message."""


def screenshots(pages: Sequence[Path], out: Path) -> list[Path]:
    """Serve the site locally and photograph the pages."""
    out.mkdir(parents=True, exist_ok=True)
    handler = partial(QuietHandler, directory=str(SITE))
    images = []
    with ThreadingHTTPServer(('127.0.0.1', 0), handler) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        for page in pages:
            path = rendered(page).relative_to(SITE).as_posix()
            name = page.relative_to(DOCS).with_suffix('.png').as_posix()
            image = out / name.replace('/', '-')
            with tempfile.TemporaryDirectory() as profile:
                subprocess.run(
                    [
                        'firefox',
                        '--headless',
                        '--no-remote',
                        '--profile',
                        profile,
                        '--window-size=1400',
                        '--screenshot',
                        str(image),
                        f'http://127.0.0.1:{server.server_port}/{path}',
                    ],
                    check=True,
                    capture_output=True,
                    timeout=60,
                )
            images.append(image)
        server.shutdown()
    return images


def main() -> int:
    """Build, check and photograph; return the exit code."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pages', nargs='*', type=Path)
    parser.add_argument('--out', type=Path, help='screenshot directory')
    options = parser.parse_args()
    chosen = [page.resolve() for page in options.pages]
    pages = sorted(DOCS.rglob('*.md'))
    for page in chosen:
        if page not in pages:
            parser.error(f'not a page in {DOCS}: {page}')

    problems = build()
    if not any('failed' in problem for problem in problems):
        problems += check_navigation(pages)
        for page in pages:
            problems += check_page(page)
        out = options.out or Path(tempfile.gettempdir()) / 'docs-shots'
        for image in screenshots(chosen, out):
            sys.stdout.write(f'screenshot: {image}\n')

    for problem in problems:
        sys.stdout.write(f'PROBLEM {problem}\n')
    sys.stdout.write(f'{len(pages)} pages, {len(problems)} problems\n')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
