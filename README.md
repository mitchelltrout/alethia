# alethia

The Library of Alethia — a static document site publishing the founding
documents of a digital-nation concept, with a small Flask backend for interest
registration.

**Stack:** Python · Flask · static HTML/CSS

## What it does

Publishes a set of long-form founding documents — charter, civic guide,
credential specification, examination, founding pathway, technical
specification — as a browsable site.

The architecture follows from the content: documents don't change often, so the
site is static and fast, and Flask handles only the one thing that genuinely
needs a server — registering interest. No database framework, no CMS, no build
pipeline for content that is fundamentally a set of documents.

## Running it

```bash
pip install -r requirements.txt
python app.py
```

The static site can also be served on its own; the Flask app is only needed for
registration.

## Status

Documents published and the site works. A concept project — the writing is the
substance, the site is how it's read.
