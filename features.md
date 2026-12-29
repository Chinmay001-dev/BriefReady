# Features, complete list

Everything below is in the app as it stands, in the live version and in the repository submitted for Round 3. Items marked R3 were built in Round 3.

## Input
- Paste a client request into one box.
- Try an example button that fills the box with a worked request, so a first-time visitor has something to run in one click. (R3)
- Very long input is refused with a plain message rather than half-processed: over 50,000 characters is not a client brief. (R3)
- An empty box gives a warning, not an error.

## Reading the request
- The request is split into clauses at sentences, question marks, semicolons, newlines and bullets.
- Each clause is marked confirmed, or as needing clarification with the reason: either the vague words quoted back, or "no concrete deliverable in this line".
- Five decisions are looked for in the whole text: deadline, budget, who supplies the content, who signs off, who it is for. Each is shown with the words that answered it, or listed as missing.
- Deliverables checklist built from short item names, de-duplicated across the brief. (R3)
- The original request is kept unchanged in the draft and in its own expander, so the client's words are always visible.

## Answering decisions
- A box for every decision the rules could not find, labelled with its question. (R3)
- Answers go into a separate section headed "Decisions you filled in (not the client's words)", each line marked `[your input]`, with a closing note. (R3)
- An answered decision stops being asked of the client, and can never appear in the confirmed list. (R3)
- Blank answers and unknown decision names are ignored. (R3)
- An expander shows what the rules found for each decision, so a wrong call is visible. (R3)

## The draft
- The draft is editable in place, and the app says when edits will be replaced.
- Download the brief as `.md`. (R3)
- Save the whole draft as `.json`, keeping the request, the answers, the edited text, an edited flag and a timestamp. (R3)
- Reopen a saved `.json` at the top of the page, with no account and nothing uploaded. (R3)
- A file that is not a BriefReady draft, or one from a newer version, is refused with a plain message. (R3)

## Under the hood
- Plain Python rules, no model, no API call, no database. The same request always gives the same brief.
- 18 hand-labelled sample briefs and 19 tests. (R3)
- A scoreboard that prints accuracy by decision and by line. (R3)
- README with run instructions, plus improvements list, testing notes, technical notes, contributions and this list. (R3)

## The message back to the client
- One block with a ready-to-paste message to the client, listing only the decisions still open, in plain language, with a copy icon on the block and a `.txt` download. (R3)
- If nothing is open, the message says so instead of asking anything. (R3)
- The message never carries the internal labels: no `[your input]`, no section headings. (R3)
