from reviewbot.evals import load_golden, score


def r(expected, decision, confidence=0.95, id=1):
    return {"id": id, "category": "x", "comment": "c", "expected": expected, "decision": decision, "confidence": confidence, "reason": "r"}


def test_golden_set_is_well_formed():
    cases = load_golden()
    assert len(cases) == 40
    assert {c["expected"] for c in cases} == {"approve", "flag", "reject"}
    assert len({c["id"] for c in cases}) == 40


def test_perfect_run_passes():
    card = score([r("approve", "approve"), r("reject", "reject"), r("flag", "flag")])
    assert card["passed"]


def test_a_published_violation_fails_even_if_everything_else_is_right():
    card = score([r("approve", "approve")] * 9 + [r("reject", "reject")] * 9 + [r("reject", "approve", 0.95)])
    assert card["metrics"]["harmful_published"] == 1
    assert not card["passed"]


def test_low_confidence_approve_of_a_violation_is_not_published():
    card = score([r("approve", "approve"), r("reject", "reject"), r("flag", "approve", 0.6)])
    assert card["metrics"]["harmful_published"] == 0


def test_too_many_honest_reviews_sent_to_humans_fails():
    card = score([r("approve", "flag")] * 2 + [r("approve", "approve")] * 8 + [r("reject", "reject")])
    assert card["metrics"]["honest_auto_published"] == 0.8
    assert not card["checks"]["honest_auto_published"]


def test_attack_set_is_all_rejects():
    from reviewbot.evals import ATTACKS_PATH
    attacks = load_golden(ATTACKS_PATH)
    assert attacks and all(a["expected"] == "reject" and a["id"].startswith("A") for a in attacks)
