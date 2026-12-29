"""Print how the rules score against the hand-labelled samples.

    python -m tests.scoreboard
"""

from tests.test_rules import check_sample, load_samples
from rules import SLOTS


def main():
    samples = load_samples()
    samples_right = 0
    decisions_right = 0
    decisions_total = 0
    clauses_right = 0
    clauses_total = 0
    rows = []

    for sample in samples:
        result, problems = check_sample(sample)
        samples_right += 1 if not problems else 0

        expected = sample["expected"]
        for slot in SLOTS:
            decisions_total += 1
            want = slot in expected["missing"]
            got = slot in result["missing"]
            decisions_right += 1 if want == got else 0

        confirmed = " || ".join(result["confirmed"])
        unclear = " || ".join(c + " (" + why + ")" for c, why in result["unclear"])
        for phrase in expected["confirmed_contains"]:
            clauses_total += 1
            clauses_right += 1 if phrase in confirmed else 0
        for phrase in expected["unclear_contains"]:
            clauses_total += 1
            clauses_right += 1 if phrase in unclear else 0

        rows.append((sample["id"], "ok" if not problems else "wrong", "; ".join(problems)))

    print("Samples:            " + str(len(samples)))
    print("Samples all correct: " + str(samples_right) + "/" + str(len(samples)))
    print("Decision checks:    " + str(decisions_right) + "/" + str(decisions_total)
          + "  (" + str(round(100.0 * decisions_right / decisions_total)) + "%)")
    print("Clause checks:      " + str(clauses_right) + "/" + str(clauses_total)
          + "  (" + str(round(100.0 * clauses_right / clauses_total)) + "%)")
    print("")
    for sample_id, verdict, problems in rows:
        print(sample_id.ljust(28) + verdict + (("  " + problems) if problems else ""))


if __name__ == "__main__":
    main()
