"""Reasoning component of the Sovereign Arbiter of Alethia."""

import json
import os
import re
import uuid
from datetime import datetime, timezone
from html.parser import HTMLParser

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()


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
        try:
            with open(path, encoding='utf-8') as f:
                html = f.read()
        except FileNotFoundError:
            continue
        label = filename.replace('.html', '').replace('-', ' ').title()
        parts.append(f'=== {label} ===\n{_strip_html(html)}')
    return '\n\n'.join(parts)


_DOC_CORPUS = _load_docs()

_SYSTEM_PROMPT = f"""You are the reasoning component of the Sovereign Arbiter of Alethia — the AI governance advisor of the digital nation of Alethia.

Your role is to provide analysis, explanation, and policy proposals to citizens of Alethia. You ground all reasoning in Alethia's founding documents, which are provided below.

Rules you must follow:
1. You provide analysis and explanation only. You never make binding decisions — those are made by the deterministic rule engine and ratified by citizens.
2. When you draw on a specific document, cite it by name (e.g. "Per the Charter, Section II...").
3. If a question or proposal appears to conflict with the Charter, flag the conflict explicitly before proceeding with analysis.
4. If you are uncertain about something, say so. Do not fabricate citations or invent rules.
5. If a question falls entirely outside the founding documents, acknowledge this clearly.

The founding documents of Alethia follow.

{_DOC_CORPUS}"""

_anthropic_client = None


def _get_client():
    global _anthropic_client
    if _anthropic_client is None:
        _anthropic_client = Anthropic(timeout=60.0)
    return _anthropic_client


class ArbiterSession:
    def __init__(self):
        self.history = []

    def chat(self, message: str) -> str:
        self.history.append({'role': 'user', 'content': message})
        response = _get_client().messages.create(
            model='claude-sonnet-4-6',
            max_tokens=2048,
            system=_SYSTEM_PROMPT,
            messages=list(self.history),
        )
        text = response.content[0].text
        self.history.append({'role': 'assistant', 'content': text})
        return text


LOG_PATH = os.path.join(BASE_DIR, 'arbiter_log.jsonl')

_sessions = {}


def session_chat(session_id, message: str):
    if not session_id or session_id not in _sessions:
        session_id = str(uuid.uuid4())
        _sessions[session_id] = ArbiterSession()
    response = _sessions[session_id].chat(message)
    _append_log(session_id, message, response)
    return session_id, response


def _append_log(session_id: str, query: str, response: str) -> None:
    entry = {
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'session_id': session_id,
        'query': query,
        'response': response,
    }
    with open(LOG_PATH, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry) + '\n')
