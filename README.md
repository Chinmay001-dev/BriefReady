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

## Limits

The rules cover common website, app and software briefs. Unusual phrasing gets quoted for review instead of guessed at, and the draft is editable so a person can correct it before sending.
