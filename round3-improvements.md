# Round 3: the three improvements

These are the three improvements promised in the Round 2 document, written as what was actually built.

## 1. Answer a missing decision inside the app, kept apart from the client's words

Round 2 could only tell you which decisions were missing and what to ask the client. Now every missing decision has a box in the app. Type the answer there and it goes into the brief under "Decisions you filled in (not the client's words)", marked `[your input]` on every line, and the matching question is dropped from the list you send the client.

The brief closes with one line saying those entries were added by you and not written by the client, so nobody can mistake your assumption for something the client said. Answers are kept out of the confirmed list, which only ever holds the client's own sentences.

## 2. Test the rules against a small hand-labelled set of sample briefs

The rules are plain Python with no model, so they can be tested the same way twice. `samples/briefs.json` holds 18 sample requests written by hand and labelled by hand: which of the five decisions each one states, which lines should come back confirmed, and which should come back as needing clarification. `tests/test_rules.py` runs the rules against every sample and fails on any disagreement, and `tests/scoreboard.py` prints the score.

Writing the labels found four real bugs, which are fixed: an audience was being detected from phrases like "for our new brand", "signs off" was not recognised (only "sign-off"), first-person supply of content ("we can send", "we'll handle", "I'll provide") was missed, and a deadline written as "go live in March" was missed. Before those fixes, 4 of the 6 samples in the second, blind batch failed. All 18 pass now, with 90 of 90 decision checks and 52 of 52 line checks correct.

## 3. Export a draft to a file and reopen it without an account

The draft can be downloaded as a `.md` file, which is the brief itself, or as a `.json` file that keeps the request, your answers and your edits. Drop that `.json` back into the app at the top of the page and the whole draft comes back, with no sign-in and nothing sent anywhere. The file carries a format name and a version number, so a file that is not a BriefReady draft, or one saved by a newer version, is refused with a plain message instead of half-loading.

## Also fixed: the checklist rough edge named in the Round 2 document

The Round 2 document called out the checklist as repeating whole sentences. It now lists short item names: the cafe example in that document comes back as website, menu page, contact page and gallery instead of four sentences. This is a formatting fix, as the document said, not a change to what the rules decide.

## Not one of the three, but what the answers are for

The brief now hands back the message to send the client: one block with a ready-to-paste message that asks only the decisions still open, in plain language, with a copy icon and a `.txt` download. It is built from the same answers the brief uses, so answering a decision in the app removes it from the message as well. This is not claimed as one of the three promised improvements; it is the step that makes the answers useful outside the app.
