# Technical notes

## Architecture

Three files carry the product. `rules.py` holds every decision the app makes and has no streamlit import, so it can be tested on its own. `app.py` is the page and the only place that touches streamlit. `samples/briefs.json` and `tests/` hold the labelled set and the checks, and are read at runtime only to display the counts.

The data flow is one direction and has no hidden state:

1. The request text arrives from the text box.
2. `analyse()` splits it into clauses, marks each confirmed or unclear with a reason, finds the five decisions, and builds the checklist and the questions. It returns a plain dictionary and never rewrites the client's words.
3. `merge_answers()` takes the decisions the person answered and removes them from the missing list, so the same dictionary drives the brief, the questions and the message to the client.
4. `to_brief()` renders the brief as text. `client_message()` renders the message back to the client from the same dictionary and answers. `build_draft_file()` packages the request, the answers, the edited brief, an edited flag and a timestamp into one JSON object with a format name and a version number.
5. `read_draft_file()` checks that object before anything is restored: wrong format, missing source, unreadable answers or a newer version are refused with a plain message rather than half-loaded.

There is no model, no API call, no database and no server-side storage, so the same request always produces the same brief. Session state holds only what the page needs between reruns, and the saved file is the only persistence.

Deployment is Streamlit Community Cloud from the repository's main branch: the app is public, needs no account, and rebuilds on every push. Python 3.11 or newer is recommended because streamlit 1.68 requires it; on 3.10 pip resolves 1.65, which the app also runs on, verified from a clean clone.

## What changed

`rules.py`
- `find_slot()` pulls the words that answer each of the five decisions out of the text, and `slot_claimed()` says whether a clause states one of them. A clause that states a decision now counts as confirmed, which is why "Our manager approves the design" stops being reported as unclear.
- The audience is only matched against words that name people (customers, clients, users, parents, team, and so on). "For our new brand" and "for our bakery" no longer count, because they name the client, not the reader.
- Content supply is one pattern, `ASSET_PATTERN`, used both for the decision and for confirming the clause, and it covers first person ("we can send", "we'll handle", "I'll provide").
- `checklist_items()` builds the checklist from short names instead of whole sentences: a container word (page, form, app, site, dashboard, store) is joined to the word in front of it when that word describes it, so "a menu page" becomes "menu page" and "a gallery of our food" becomes "gallery". Items are de-duplicated across the brief.
- `clean_answers()` drops blank answers and any decision name the app does not know.
- `merge_answers()` takes answered decisions out of the missing list and rebuilds the questions.
- `to_brief()` takes the answers as a second argument and adds a "Decisions you filled in (not the client's words)" section, with `[your input]` on each line and a closing note. Answered decisions never appear in the confirmed list.
- `build_draft_file()` and `read_draft_file()` write and check the saved draft: format name `briefready-draft`, version 2, the request text, the answers, the brief as it stood (edits included), an edited flag and a timestamp. Anything else, or a newer version, is refused with a message.

`app.py`
- The request box, a generate button, then a section for each decision still missing, with the question as the label.
- "Add my answers to the brief" regenerates the draft with the answers in it.
- An expander shows what the rules found for each decision, so a wrong call is visible instead of hidden.
- Two download buttons, `.md` and `.json`, and an upload box at the top that reopens a saved `.json`.
- Nothing leaves the browser. There is no account, no server storage and no model call.

`samples/briefs.json`, `tests/test_rules.py`, `tests/scoreboard.py`
- 18 labelled samples, 19 unit tests, and a scoreboard that prints accuracy by decision and by line.

## Why no model

The product's promise is that it shows exactly which words are doing the work. A model would rewrite the client and make that impossible to check, so the rules stay plain Python, and the tests are what makes them trustworthy.

## Limits

English only. The rules cover common website, app and software briefs; unusual phrasing is quoted for review rather than guessed at. The sample set is small by design and is there to catch regressions.

## The message back to the client

`client_message()` takes the same result and the same answers the brief was built from and writes the message a person can paste into WhatsApp or email. It asks only the decisions that are still open, after the answers are applied, and says plainly when nothing is open. It carries no internal labels, so the client sees questions rather than the app's vocabulary. The tests check the count of questions, that an answered decision is not asked again, and that none of the internal strings leak into the message.
