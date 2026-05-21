#!/usr/bin/env python3
"""
Interest registration server — The Library of Alethia.

Stores an interest count and optional email addresses in a local SQLite
database (interest.db). No third-party services. No tracking.

Usage:
    python server.py              # http://127.0.0.1:5000
    python server.py --port 8080
    python server.py --host 0.0.0.0 --port 80

To swap the database later, replace db_connect() with your preferred
backend (Postgres, MySQL, etc.) — the rest of the code is unchanged.
"""

import argparse
import os
import re
import sqlite3

from flask import Flask, jsonify, request, send_from_directory

import arbiter

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, 'interest.db')

app = Flask(__name__)


# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

def db_connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('''
        CREATE TABLE IF NOT EXISTS interest (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            email    TEXT,
            recorded TEXT NOT NULL DEFAULT (datetime('now'))
        )
    ''')
    conn.commit()
    return conn


def valid_email(addr):
    return bool(re.match(r'^[^@\s]+@[^@\s]+\.[^@\s]+$', addr))


# ---------------------------------------------------------------------------
# API
# ---------------------------------------------------------------------------

@app.post('/interest')
def record_interest():
    """Record an anonymous expression of interest (no email)."""
    with db_connect() as conn:
        conn.execute('INSERT INTO interest (email) VALUES (NULL)')
        count = conn.execute('SELECT COUNT(*) FROM interest').fetchone()[0]
    return jsonify({'ok': True, 'count': count})


@app.post('/interest/notify')
def record_notify():
    """Attach an email to an existing interest record for notification purposes.
    Does not increment the count — the count was already recorded via /interest."""
    data  = request.get_json(silent=True) or {}
    email = (data.get('email') or '').strip().lower() or None

    if not email:
        return jsonify({'error': 'Email required'}), 400
    if not valid_email(email):
        return jsonify({'error': 'Invalid email address'}), 400

    with db_connect() as conn:
        exists = conn.execute(
            'SELECT id FROM interest WHERE email = ?', (email,)
        ).fetchone()
        if not exists:
            # Update the most recent anonymous entry with this email
            row = conn.execute(
                'SELECT id FROM interest WHERE email IS NULL ORDER BY id DESC LIMIT 1'
            ).fetchone()
            if row:
                conn.execute('UPDATE interest SET email = ? WHERE id = ?', (email, row['id']))
            else:
                conn.execute('INSERT INTO interest (email) VALUES (?)', (email,))

    return jsonify({'ok': True})


@app.get('/interest/count')
def get_count():
    with db_connect() as conn:
        count = conn.execute('SELECT COUNT(*) FROM interest').fetchone()[0]
    return jsonify({'count': count})


# ---------------------------------------------------------------------------
# Arbiter
# ---------------------------------------------------------------------------

@app.get('/arbiter')
def arbiter_page():
    return send_from_directory(BASE_DIR, 'arbiter.html')


@app.post('/arbiter/chat')
def arbiter_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()
    if not message:
        return jsonify({'error': 'message is required'}), 400
    session_id = data.get('session_id') or None
    try:
        session_id, response = arbiter.session_chat(session_id, message)
        return jsonify({'session_id': session_id, 'response': response})
    except Exception:
        return jsonify({'error': 'The Arbiter is temporarily unavailable.'}), 500


# ---------------------------------------------------------------------------
# Static site
# ---------------------------------------------------------------------------

@app.get('/')
@app.get('/<path:filename>')
def static_files(filename='index.html'):
    return send_from_directory(BASE_DIR, filename)


# ---------------------------------------------------------------------------

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Library of Alethia server')
    parser.add_argument('--host', default='127.0.0.1')
    parser.add_argument('--port', type=int, default=3006)
    args = parser.parse_args()
    print(f'Serving at http://{args.host}:{args.port}')
    app.run(host=args.host, port=args.port, debug=False)
