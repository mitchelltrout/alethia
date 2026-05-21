"""Reasoning component of the Sovereign Arbiter of Alethia."""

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
