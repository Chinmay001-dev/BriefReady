import json
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path

import streamlit as st

from rules import (SLOTS, QUESTIONS, analyse, build_draft_file, client_message,
                   merge_answers, read_draft_file, to_brief)

def check_counts():
    """The real numbers, read from the repository, so the page cannot drift from it."""
    samples = tests = None
    try:
        root = Path(__file__).resolve().parent
        samples = len(json.loads((root / "samples" / "briefs.json").read_text(encoding="utf-8")))
    except Exception:
        samples = None
    try:
        root = Path(__file__).resolve().parent
        if str(root) not in sys.path:
            sys.path.insert(0, str(root))
        suite = unittest.defaultTestLoader.loadTestsFromName("tests.test_rules")
        tests = suite.countTestCases()
    except Exception:
        tests = None
    return samples, tests


def honesty_line(samples, tests):
    """One line that only claims the counts that could actually be read."""
    parts = []
    if samples:
        parts.append(str(samples) + " labelled sample briefs")
    if tests:
        parts.append(str(tests) + " checks")
    if not parts:
        return "Rules only, no model. Save a draft and reopen it with no account."
    joined = parts[0] if len(parts) == 1 else " and ".join(parts)
    return "Rules only, no model. " + joined + " keep the rules honest. Save a draft and reopen it with no account."


SAMPLES, TESTS = check_counts()

st.set_page_config(page_title="BriefReady", page_icon="📝")
st.title("BriefReady")
st.caption("Paste what a client sent you, and get back what they actually asked for, what is too vague to act on, and what to ask before you quote.")
st.caption(honesty_line(SAMPLES, TESTS))

EXAMPLE = ("Hi, we run a small cafe in Jaipur and we need a website. It should look modern and clean. "
           "We want a menu page, a contact page and a gallery of our food. Budget is Rs 15,000. "
           "We will supply the photos.")

if st.button("Start with the example request"):
    st.session_state["request_box"] = EXAMPLE
    st.session_state["auto_generate"] = True
    st.rerun()

st.caption("One click fills the box below with a real request and runs it, so you can see the output before pasting your own.")

def friendly_time(stamp):
    """A saved-at time the person can read, in their own timezone."""
    if not stamp:
        return ""
    try:
        when = datetime.fromisoformat(stamp)
    except ValueError:
        return stamp
    if when.tzinfo is None:
        when = when.replace(tzinfo=timezone.utc)
    try:
        from zoneinfo import ZoneInfo
        when = when.astimezone(ZoneInfo("Asia/Kolkata"))
        label = " IST"
    except Exception:
        when = when.astimezone(timezone.utc)
        label = " UTC"
    return when.strftime("%d %b %Y, %H:%M") + label


st.session_state.setdefault("result", None)
st.session_state.setdefault("answers", {})

for pending, widget in (("pending_request", "request_box"), ("pending_draft", "draft_box")):
    if pending in st.session_state:
        st.session_state[widget] = st.session_state.pop(pending)
if "pending_answers" in st.session_state:
    for _slot, _value in st.session_state.pop("pending_answers").items():
        st.session_state["ans_" + _slot] = _value

def reopen_controls():
    """The upload box, kept next to the saving controls rather than on the first screen."""
    uploaded = st.file_uploader("Choose the .json file", type=["json"], key="uploader")
    if uploaded is None:
        return
    signature = uploaded.name + ":" + str(uploaded.size)
    if st.session_state.get("loaded_signature") == signature:
        return
    try:
        data = read_draft_file(json.loads(uploaded.getvalue().decode("utf-8")))
    except Exception as exc:
        st.error("Could not open that file: " + str(exc))
        return
    st.session_state["loaded_signature"] = signature
    st.session_state["result"] = analyse(data["source"])
    st.session_state["answers"] = data["answers"]
    st.session_state["generated_text"] = to_brief(st.session_state["result"], data["answers"])
    st.session_state["opened_note"] = friendly_time(data["saved_at"]) or "an earlier session"
    st.session_state["pending_request"] = data["source"]
    st.session_state["pending_draft"] = data["brief"]
    st.session_state["pending_answers"] = data["answers"]
    st.rerun()


if st.session_state.get("opened_note"):
    st.info("Opened the draft saved on " + st.session_state["opened_note"] + ". Nothing was sent anywhere; it is all in this page.")

request_text = st.text_area("Paste the client's request", height=220, key="request_box")

if st.button("Generate brief", type="primary") or st.session_state.pop("auto_generate", False):
    if not request_text.strip():
        st.warning("Paste a request first.")
    elif len(request_text) > 50000:
        st.warning("That is longer than a client brief (" + str(len(request_text)) + " characters). Paste the part that matters, or split it.")
    else:
        result = analyse(request_text)
        st.session_state["result"] = result
        st.session_state["answers"] = {}
        st.session_state["opened_note"] = ""
        for slot in SLOTS:
            st.session_state["ans_" + slot] = ""
        st.session_state["generated_text"] = to_brief(result)
        st.session_state["draft_box"] = st.session_state["generated_text"]

result = st.session_state.get("result")

if result:
    answers = st.session_state["answers"]
    shown = [s for s in SLOTS if s in result["missing"] or s in answers]

    if shown:
        st.subheader("Decisions the request does not settle")
        st.caption("The rules could not find these in the text. Answer one here and it goes into the brief as your input, kept separate from what the client wrote.")
        for slot in shown:
            st.text_input(slot + ": " + QUESTIONS[slot], key="ans_" + slot,
                          placeholder="Type the decision, or leave it empty to keep asking the client")
        if st.button("Add my answers to the brief"):
            answers = {s: st.session_state.get("ans_" + s, "") for s in SLOTS}
            st.session_state["answers"] = {s: v for s, v in answers.items() if v.strip()}
            merged = merge_answers(result, st.session_state["answers"])
            st.session_state["generated_text"] = to_brief(result, st.session_state["answers"])
            st.session_state["draft_box"] = st.session_state["generated_text"]
            st.rerun()

    with st.expander("What the rules found in the request"):
        for slot in SLOTS:
            value = result["found"][slot]
            st.write(("**" + slot + ":** " + value) if value else ("**" + slot + ":** not found"))

if st.session_state.get("draft_box"):
    st.subheader("Your draft")
    draft_text = st.text_area("Edit it here, then download or copy", height=420, key="draft_box")
    edited = draft_text != st.session_state.get("generated_text", "")
    st.caption("Editing is kept while this page is open. Download it to keep it, or to open it again later. Generating again replaces your edits.")

    payload = build_draft_file(result, draft_text, st.session_state.get("answers", {}), edited)
    left, right = st.columns(2)
    with left:
        st.download_button("Download the draft (.md)", data=draft_text,
                           file_name="briefready-brief.md", mime="text/markdown",
                           key="download_md")
    with right:
        st.download_button("Save it to reopen later (.json)",
                           data=json.dumps(payload, indent=2),
                           file_name="briefready-draft.json", mime="application/json",
                           key="download_json")
    st.caption("The .json keeps the request, your answers and your edits, so it can be reopened here with no account. The .md is the brief itself.")


    with st.expander("The request, unchanged"):
        st.write(result["source"])

    st.subheader("The message back to the client")
    st.caption("Paste this into WhatsApp or email. It asks only what the brief still needs, in the client's own terms.")
    who = st.text_input("Who are you writing to? (optional)", key="client_name",
                        placeholder="e.g. Anita")
    message = client_message(result, st.session_state.get("answers", {}), who)
    st.code(message, language=None)
    st.download_button("Download the message (.txt)", data=message,
                       file_name="briefready-questions.txt", mime="text/plain",
                       key="download_msg")

with st.expander("How this build is checked"):
    st.write("**Answers stay yours.** A decision you fill in is marked `[your input]` and kept out of the client's own words.")
    if SAMPLES and TESTS:
        st.write("**" + str(SAMPLES) + " labelled sample briefs and " + str(TESTS) + " checks.** Every sample says which decisions it states and which lines should be confirmed or flagged; the tests fail if the rules disagree.")
    else:
        st.write("**A hand-labelled sample set and its checks.** Every sample says which decisions it states and which lines should be confirmed or flagged; the tests fail if the rules disagree.")
    st.write("**Save and reopen with no account.** The draft leaves as a `.json` file and comes back through the upload box, with nothing stored on a server.")

with st.expander("Reopen a draft you saved earlier"):
    reopen_controls()
