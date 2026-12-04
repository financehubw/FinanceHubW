import pytest
import risk


@pytest.mark.parametrize("text", ["Buy HDFC now before results", "Analysts see a target price of 2000",
                                  "Investors should sell bank stocks", "This is a guaranteed winner", "Act now!"])
def test_blocked(text):
    assert risk.assess(text)[0] == "block"


@pytest.mark.parametrize("text", ["Bitcoin jumps 5% overnight", "Reliance shares surge 4% after results",
                                  "Breaking: SEBI reportedly to probe", "$NVDA falls 3%"])
def test_held(text):
    assert risk.assess(text)[0] == "hold"


@pytest.mark.parametrize("text", ["RBI keeps repo rate at 6.5%, says inflation is easing",
                                  "RBI to buy bonds worth 20,000 crore today", "Rupee ends flat against the dollar"])
def test_posted(text):
    assert risk.assess(text)[0] == "post"


def test_low_agreement_is_held():
    verdict, why = risk.assess("RBI keeps repo rate at 6.5%", passes=2, min_passes=2)
    assert verdict == "hold" and "only just passed" in why[0]
