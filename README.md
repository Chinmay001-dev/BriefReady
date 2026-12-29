# BriefReady

Turns a vague project request into a draft brief you can actually work from.

Paste what a client sent you. The app gives back the same text unchanged, then separates it into what was confirmed, what is too vague to act on, which decisions are still missing, a deliverables checklist and the questions to ask before starting.

The original wording is kept on purpose. The point is not to rewrite the client, it is to show exactly which words are doing the work and which are not.

## How it works

Plain Python rules, no model and no API. `rules.py` splits the request into clauses, checks each one for a concrete deliverable or a vague qualifier, and looks for the decisions that a project cannot start without: deadline, budget, who supplies content, who signs off, who it is for. `app.py` is the Streamlit page.

A clause is only marked confirmed when the text actually says it. Vague words like "modern" or "ASAP" are quoted back and turned into a question. Anything missing is listed rather than invented.

## Run it locally

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py

## Live app
https://briefready-med7rwuupmcccyvju97xrp.streamlit.app

## Round 3 additions

- Answer a decision the request does not settle, inside the app. The answer is marked `[your input]` and kept out of the client's own words.
- `samples/briefs.json` is a hand-labelled set of 18 sample requests, checked by `tests/test_rules.py`.
- Save the draft as `.md` or `.json` and reopen the `.json` in the app with no account.

## Checks

    python -m unittest discover -s tests -t .
    python -m tests.scoreboard

The tests need no streamlit and no network: they import `rules.py` only, so they run anywhere Python 3 runs. The page itself is not covered by them.

## Requirements

`pip install -r requirements.txt`. The range `streamlit>=1.65,<2` installs 1.65 on Python 3.10 and 1.68 or newer on Python 3.11 and above; both run the app. Python 3.11 or newer is recommended, because streamlit 1.68 requires it.

## Limits

The rules cover common website, app and software briefs. Unusual phrasing gets quoted for review instead of guessed at, and the draft is editable so a person can correct it before sending.
