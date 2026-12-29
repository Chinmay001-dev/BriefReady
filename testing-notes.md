# Testing notes

## How it was tested

1. `python -m unittest discover -s tests -t .` runs the checks: 19 tests, covering the 18 labelled samples, the answered-decision behaviour, the message to the client, the draft file round trip, and the core workflow.
2. `python -m tests.scoreboard` prints the sample-by-sample score.
3. `python3 -m streamlit run app.py`, then a scripted browser run of the whole flow: paste a request, generate, answer the missing sign-off, add the answer to the brief, download the `.json`, reload the page, upload the same file, and read the draft back.

## What the rules score

- Samples: 18
- Samples entirely correct: 18 of 18
- Decision checks (5 decisions per sample): 90 of 90
- Line checks (lines that must be confirmed or flagged): 52 of 52

## What testing found and what was fixed

The samples were written and labelled before the rule changes. The first batch of 12 exposed four weaknesses: audience phrases like "for our new brand" were treated as an audience, "signs off" was not recognised, clauses that state a decision (a sign-off, a deadline) were treated as having no concrete content, and design deliverables such as a logo or a gallery were not recognised as deliverables. The second batch of 6, written without looking at the rules, was run before any further change: 4 of the 6 failed, all on first-person content supply ("we can send", "we'll handle", "I'll provide"), on "go live in March" as a deadline, and on "logo" and "pitch deck" as deliverables. Those were fixed and all 18 pass.

One label was wrong in the first run, not the rules: a sample that stated a budget but no date was labelled as though the date had been stated. The label was corrected.

## The whole flow in a browser

Run against the app locally: paste a request, generate the brief, fill the sign-off box, add the answer, download the `.json`, reload the page, upload that file. The reopened draft was identical to the saved one, including the `[your input]` line, and the page raised no errors.

## Second browser run, the awkward paths

- Generating twice in a row: the second generate clears the answers and brings the questions back, instead of leaving a stale answer in the brief.
- Answering two decisions at once: both land under "Decisions you filled in", both marked `[your input]`, and neither question is asked any more.
- Uploading a file that is not a draft: refused with "Could not open that file: that file is not a BriefReady draft", with the page still usable.
- No page errors in either run.

## Checklist

The cafe request from the Round 2 document now gives a checklist of website, menu page, contact page and gallery, and that is asserted in the tests, because the Round 2 document named the repeated sentences as a rough edge.

## Clean clone, installed the way a stranger would

A fresh clone of the branch into an empty directory, a new virtual environment, then `pip install -r requirements.txt` exactly as the README says. The install exits 0 and resolves streamlit 1.65 on Python 3.10; on Python 3.11 or newer it resolves 1.68 or later, because streamlit 1.68 requires 3.11. The tests pass there with no other setup, and the app boots and answers its health check. Nothing depends on a file left behind by earlier work.

On that clean clone, at phone width, the whole journey: example request, generate, answer the sign-off, download the `.md` and the `.json`, reload the page, reopen the `.json`. The answer came back in its field, the brief came back with the `[your input]` line, the `.md` dropped the answered question, and the page raised no errors. The browser console showed no errors or warnings, and the server log was clean.

## What is not covered

The rules only handle English text. Very unusual phrasing is quoted for review rather than guessed at, which is the safe failure, but it means a line can be marked as needing clarification when a person would read it fine. The sample set is 18 briefs, which is enough to catch regressions in these rules and not enough to claim accuracy on every kind of request.

## The message back to the client

Checked in the browser at phone width (390 by 844): the message block appears after the draft with the copy icon, the `.txt` download saves as briefready-questions.txt, and the page raised no errors. In the tests: four checks cover the question count, an answered decision not being asked again, the all-covered wording, and none of the internal labels appearing in the message.

## The greeting on the message to the client

The message opens "Hello," when no client name is known and "Hi Anita," when one is, with the comma attached and no stray space. Four tests hold it: no name, a name, a blank or whitespace name falling back to "Hello,", and a name typed with a stray comma tidied to "Hi Anita,". Checked in the browser at phone width: the example gives "Hello," and typing a name in the optional field gives "Hi Anita," after Enter.
