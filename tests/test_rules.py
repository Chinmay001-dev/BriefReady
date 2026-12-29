"""Run the rules against the hand-labelled sample briefs in samples/briefs.json.

    python -m tests.test_rules

Each sample says which decisions the rules should find missing, and which lines
should come back confirmed or needing clarification. Nothing here calls a model
or the network: same input, same result, every time.
"""

import json
import unittest
from pathlib import Path

from rules import (SLOTS, analyse, build_draft_file, client_message,
                   merge_answers, read_draft_file, to_brief)

SAMPLES = Path(__file__).resolve().parent.parent / "samples" / "briefs.json"


def load_samples():
    return json.loads(SAMPLES.read_text(encoding="utf-8"))


def check_sample(sample):
    """Every way this sample and the rules disagree, as plain sentences."""
    expected = sample["expected"]
    result = analyse(sample["request"])
    problems = []

    got_missing = list(result["missing"])
    want_missing = list(expected["missing"])
    for slot in want_missing:
        if slot not in got_missing:
            problems.append("decision " + slot + " should be missing but the rules found: "
                            + str(result["found"][slot]))
    for slot in got_missing:
        if slot not in want_missing:
            problems.append("decision " + slot + " is missing but the sample says it was stated")

    confirmed = " || ".join(result["confirmed"])
    for phrase in expected["confirmed_contains"]:
        if phrase not in confirmed:
            problems.append("expected confirmed line containing " + repr(phrase) + " not confirmed")

    unclear = " || ".join(c + " (" + why + ")" for c, why in result["unclear"])
    for phrase in expected["unclear_contains"]:
        if phrase not in unclear:
            problems.append("expected unclear line containing " + repr(phrase) + " not flagged")

    if len(result["questions"]) != len(got_missing):
        problems.append("question count does not match missing decisions")
    return result, problems


class SampleBriefs(unittest.TestCase):
    def test_every_sample(self):
        samples = load_samples()
        self.assertGreaterEqual(len(samples), 10, "the labelled set should have at least 10 samples")
        failures = []
        for sample in samples:
            _, problems = check_sample(sample)
            if problems:
                failures.append(sample["id"] + ": " + "; ".join(problems))
        if failures:
            self.fail("samples the rules got wrong:\n  " + "\n  ".join(failures))


class AnswersInsideTheApp(unittest.TestCase):
    request = "We want something modern and clean for our new brand."

    def test_answering_a_decision_removes_it_from_missing(self):
        result = analyse(self.request)
        self.assertIn("Budget", result["missing"])
        merged = merge_answers(result, {"Budget": "₹30,000, hosting included"})
        self.assertNotIn("Budget", merged["missing"])
        self.assertIn("Deadline", merged["missing"], "other missing decisions stay missing")

    def test_answer_is_marked_as_your_input_not_the_client(self):
        result = analyse(self.request)
        answers = {"Budget": "₹30,000, hosting included"}
        brief = to_brief(result, answers)
        self.assertIn("Decisions you filled in (not the client's words)", brief)
        self.assertIn("Budget: ₹30,000, hosting included   [your input]", brief)
        confirmed_block = brief.split("Needs clarifying")[0]
        self.assertNotIn("30,000", confirmed_block, "an answer must never appear as the client's own words")

    def test_answer_stops_the_question_being_asked(self):
        result = analyse(self.request)
        before = to_brief(result)
        after = to_brief(result, {"Budget": "₹30,000"})
        self.assertIn("What is the budget", before)
        self.assertNotIn("What is the budget", after)

    def test_blank_and_unknown_answers_are_ignored(self):
        result = analyse(self.request)
        merged = merge_answers(result, {"Budget": "   ", "Not a decision": "x"})
        self.assertIn("Budget", merged["missing"])
        self.assertEqual(merged["answered"], {})


class MessageToTheClient(unittest.TestCase):
    request = "Need a landing page ASAP. Modern look, clean design."

    def test_asks_only_what_is_open(self):
        message = client_message(analyse(self.request))
        self.assertIn("could you confirm 4 things", message)
        self.assertIn("What is the budget", message)
        self.assertNotIn("launch date", message, "a decision the request settles is not asked again")

    def test_answered_decisions_are_not_asked(self):
        message = client_message(analyse(self.request), {"Budget": "30,000"})
        self.assertIn("3 things", message)
        self.assertNotIn("What is the budget", message)

    def test_nothing_open_reads_plainly(self):
        message = client_message(analyse(
            "We need a website by 15 January. Budget is 40,000. We will supply the photos. "
            "Our manager approves the design. Our customers order cakes."))
        self.assertIn("covers everything I need", message)
        self.assertNotIn("confirm", message)

    def test_greeting_without_a_name(self):
        message = client_message(analyse(self.request))
        self.assertTrue(message.startswith("Hello,"), message.splitlines()[0])
        self.assertNotIn("Hi ,", message)
        self.assertNotIn("  ", message.splitlines()[0])

    def test_greeting_with_a_name(self):
        message = client_message(analyse(self.request), client_name="Anita")
        self.assertTrue(message.startswith("Hi Anita,"), message.splitlines()[0])

    def test_a_blank_name_falls_back_to_hello(self):
        for blank in ["", "   ", None, ", "]:
            self.assertTrue(client_message(analyse(self.request), client_name=blank).startswith("Hello,"))

    def test_a_name_with_a_stray_comma_is_tidied(self):
        message = client_message(analyse(self.request), client_name=" Anita, ")
        self.assertTrue(message.startswith("Hi Anita,"), message.splitlines()[0])

    def test_the_client_never_sees_the_internal_labels(self):
        message = client_message(analyse(self.request), {"Budget": "30,000"})
        for internal in ["[your input]", "Decisions still missing", "Confirmed requirements"]:
            self.assertNotIn(internal, message)


class DraftFile(unittest.TestCase):
    request = "We need a website by 15 January. Budget is ₹40,000."

    def test_round_trip_keeps_everything(self):
        result = analyse(self.request)
        answers = {"Audience": "parents of primary school kids"}
        text = to_brief(result, answers) + "\nMy own extra line."
        payload = build_draft_file(result, text, answers, edited=True)
        payload = json.loads(json.dumps(payload))
        back = read_draft_file(payload)
        self.assertEqual(back["source"], result["source"])
        self.assertEqual(back["answers"], answers)
        self.assertEqual(back["brief"], text)
        self.assertTrue(back["edited"])

    def test_reopened_draft_rebuilds_the_same_brief(self):
        result = analyse(self.request)
        text = to_brief(result)
        back = read_draft_file(json.loads(json.dumps(build_draft_file(result, text, {}))))
        self.assertEqual(to_brief(analyse(back["source"])), back["brief"])

    def test_a_file_that_is_not_a_draft_is_refused(self):
        for bad in [{"hello": "world"}, [], "text", {"format": "briefready-draft"},
                    {"format": "briefready-draft", "version": 99, "source": "x"},
                    {"format": "briefready-draft", "version": 2, "source": "   "}]:
            with self.assertRaises(ValueError):
                read_draft_file(bad)


class CoreWorkflow(unittest.TestCase):
    def test_original_words_are_kept(self):
        request = "We need a website by 15 January. Budget is ₹40,000."
        self.assertIn(request, to_brief(analyse(request)))

    def test_checklist_uses_short_item_names(self):
        request = ("We need a website. We want a menu page, a contact page and a gallery "
                   "of our food. Budget is 15,000.")
        self.assertEqual(analyse(request)["checklist"],
                         ["website", "menu page", "contact page", "gallery"])

    def test_nothing_is_invented(self):
        result = analyse("Website.")
        self.assertEqual(result["confirmed"], ["Website."])
        self.assertEqual(result["missing"], list(SLOTS))
        self.assertEqual(len(result["questions"]), len(SLOTS))


if __name__ == "__main__":
    unittest.main(verbosity=2)
