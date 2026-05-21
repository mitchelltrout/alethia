"""Reasoning component of the Sovereign Arbiter of Alethia."""

import os
import re
from html.parser import HTMLParser

_sessions = {}


class _HTMLStripper(HTMLParser):
    def __init__(self):
        super().__init__()
        self._chunks = []
        self._skip = False

    def handle_starttag(self, tag, attrs):
        if tag.lower() in ('script', 'style', 'head'):
            self._skip = True

    def handle_endtag(self, tag):
        if tag.lower() in ('script', 'style', 'head'):
            self._skip = False

    def handle_data(self, data):
        if not self._skip:
            self._chunks.append(data)

    def get_text(self):
        return re.sub(r'\s+', ' ', ' '.join(self._chunks)).strip()


def _strip_html(html: str) -> str:
    stripper = _HTMLStripper()
    stripper.feed(html)
    return stripper.get_text()


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DOCUMENT_FILES = [
    'welcome.html',
    'charter.html',
    'civic-guide.html',
    'examination.html',
    'founding-pathway.html',
    'technical-specification.html',
    'credential-specification.html',
    'visual-identity-guide.html',
]


def _load_docs() -> str:
    parts = []
    for filename in DOCUMENT_FILES:
        path = os.path.join(BASE_DIR, filename)
        if not os.path.exists(path):
            continue
        with open(path, encoding='utf-8') as f:
            html = f.read()
        label = filename.replace('.html', '').replace('-', ' ').title()
        parts.append(f'=== {label} ===\n{_strip_html(html)}')
    return '\n\n'.join(parts)


_DOC_CORPUS = _load_docs()

_sessions = {}
