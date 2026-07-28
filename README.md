# The Library of Alethia

A thought experiment about digital rights, written as the founding documents of
a nation that doesn't exist.

## The premise

The internet was built badly. Designed to harvest attention, engineered to
manipulate behaviour, owned by corporations whose interests run against the
people using them. That critique is common enough. What's rarer is being
specific about the alternative.

So Alethia takes the exercise seriously: if you were founding a digital nation
from nothing — no territory, no flag, no military, just people and rules — what
would you actually have to write down?

The answer turns out to be a constitution, a rights framework, a theory of
citizenship, a currency, a court, and an account of who governs and how they're
constrained. Each of those forced a real decision.

## What's in here

**The Charter** — the supreme law. Citizenship, governance, infrastructure,
justice, amendment. Nothing may contradict it, including its own government,
and it can only be amended by the citizens.

**The Bill of Digital Rights** — the centre of the whole thing:

- *Human Dignity* — citizens are not products. Attention, behaviour, identity
  and data may not be treated as commodities. You arrive as a person, not a
  demographic.
- *The Right to Silence* — privacy is the default state, not a feature you
  unlock. The burden of obtaining consent sits entirely with whoever wants the
  information. **A citizen who does nothing is not consenting to anything.**
- *Data Sovereignty* — data a citizen generates belongs to that citizen,
  exclusively.

**The Sovereign Arbiter of the Common Good** — Alethia is governed by an AI.
The interesting part isn't that choice, it's the constraint attached to it:
the Arbiter's reasoning is entirely public. Every decision, policy and ruling
publishes a complete human-readable explanation to all citizens at once. There
are no private deliberations. An unaccountable intelligence with good
intentions is still unaccountable, so accountability is written into what it
*is* rather than promised as a policy.

**Citizenship by examination** — you don't sign up, you sit an exam. It's
free, and so is the study guide, but it takes about thirty minutes of reading
before you can pass. Friction is deliberate: a nation whose entry cost is one
click gets a population that never read the rules.

**The Eranos** — an internal currency earned through contribution, never
purchased, and not cashable. Deliberately useless as a speculative asset.

Also: a Civic Guide, a Founding Pathway, a Credential Specification, a Visual
Identity Guide, and a Technical Specification.

## What it isn't

The documents say so directly, which I think is the most honest part of the
project. Alethia is a bad fit for anyone who wants frictionless signup, a
financial investment, or a platform to advertise on — forced advertising is
illegal there. Stating who a thing is *not* for is a design decision most
projects avoid making.

## The site

The founding documents are published as a static site — the writing is the
project, and static HTML is simply the least intrusive way to hand someone
a document to read. A small Flask backend handles the one thing that genuinely
needs a server: registering interest.

```bash
pip install -r requirements.txt
python app.py
```

The documents can be read on their own; the backend is optional.

## Status

The documents are written and published. Whether it becomes anything beyond a
thought experiment is an open question — the documents say that too.
