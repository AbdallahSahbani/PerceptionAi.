from perception_intel.scoring import GapComponents, gap_score, TRUTH_PENALTY

def test_gap_score_correct_is_zero():
    comps = GapComponents(
        truth_penalty=TRUTH_PENALTY["correct"],
        harm_weight=1.0,
        belief_mass=100.0,
        growth_rate=2.0,
        reach_factor=1.5,
    )
    assert gap_score(comps) == 0.0

def test_gap_score_increases_with_belief_mass():
    base = GapComponents(1.0, 1.0, 10.0, 0.0, 1.0)
    higher = GapComponents(1.0, 1.0, 20.0, 0.0, 1.0)
    assert gap_score(higher) > gap_score(base)
