import pytest

from src import parsers as p

L = 100_000
CR = 10_000_000


@pytest.mark.parametrize("text,expected", [
    ("75 lakh", 75 * L), ("75 lakhs", 75 * L), ("75 lac", 75 * L), ("seventy five lakh", 75 * L),
    ("seventy-five lakh rupees", 75 * L), ("Rs 40 lakh", 40 * L), ("around 40 lakh", 40 * L),
    ("fifty lakh", 50 * L), ("fifteen lakh", 15 * L), ("50L", 50 * L), ("1 crore", CR), ("one crore", CR),
    ("1.5 crore", 15_000_000), ("one point five crore", 15_000_000), ("one and a half crore", 15_000_000),
    ("2 crore", 2 * CR), ("ek crore", CR), ("dedh crore", 15_000_000), ("dhai crore", 25_000_000),
    ("sava crore", 12_500_000), ("paune do crore", 17_500_000), ("pachas lakh", 50 * L),
    ("pachhattar lakh", 75 * L), ("75,00,000", 7_500_000), ("7500000", 7_500_000), ("75,00,001", 7_500_001),
    ("७५ लाख", 75 * L), ("पचहत्तर लाख", 75 * L), ("1 करोड़", CR), ("20 thousand", 20_000), ("50 hazaar", 50_000),
])
def test_parse_amount(text, expected):
    assert p.parse_amount_inr(text) == expected


@pytest.mark.parametrize("text", ["", "fifty", "I don't know", "maximum possible"])
def test_parse_amount_returns_none_when_unsure(text):
    assert p.parse_amount_inr(text) is None


def test_lakh_vs_crore_never_confused():
    assert p.parse_amount_inr("75 lakh") < p.parse_amount_inr("1 crore")
    assert p.parse_amount_inr("1 crore") > 75 * L  # over the limit
    assert p.parse_amount_inr("seventeen lakh") != p.parse_amount_inr("seventy lakh")


@pytest.mark.parametrize("text,expected", [
    ("10 years", 10), ("ten years", 10), ("fifteen years", 15), ("fifty years", 50), ("15 saal", 15),
    ("das saal", 10), ("pandrah saal", 15), ("bees saal", 20), ("do saal", 2), ("36 months", 3),
    ("60 months", 5), ("180 months", 15), ("6 months", 0.5), ("dedh saal", 1.5), ("2.5 years", 2.5),
    ("three years", 3), ("twenty five years", 25), ("बारह years", 12), ("12 साल", 12), ("पंद्रह साल", 15),
    ("छत्तीस महीने", 3), ("बारह साल", 12),
])
def test_parse_tenure(text, expected):
    assert p.parse_tenure_years(text) == expected


def test_tenure_boundaries_via_parser_and_rules():
    from src.eligibility import MAX_TENURE_YEARS, MIN_TENURE_YEARS
    assert MIN_TENURE_YEARS <= p.parse_tenure_years("36 months") <= MAX_TENURE_YEARS
    assert MIN_TENURE_YEARS <= p.parse_tenure_years("180 months") <= MAX_TENURE_YEARS
    assert p.parse_tenure_years("182 months") > MAX_TENURE_YEARS


def test_hindi_number_table_complete():
    assert len(p._HI_LIST) == 100
    assert p._HI_NUMS["ek"] == 1 and p._HI_NUMS["das"] == 10 and p._HI_NUMS["pandrah"] == 15
    assert p._HI_NUMS["bees"] == 20 and p._HI_NUMS["pachas"] == 50 and p._HI_NUMS["sau"] == 100
    assert p._HI_NUMS["pachhattar"] == 75


@pytest.mark.parametrize("text,expected", [
    ("it's a flat", "residential"), ("resident shell", "residential"), ("mera ghar hai", "residential"),
    ("villa", "residential"), ("a shop in the market", "commercial"), ("dukaan hai", "commercial"),
    ("office space", "commercial"), ("a factory", "industrial"), ("industrial shed", "industrial"),
    ("farm land", "agricultural"), ("it's agricultural land", "agricultural"), ("meri khet ki zameen", "agricultural"),
    ("a gricultural", "agricultural"), ("shop and flat", None), ("a plot", None), ("farmhouse", None),
])
def test_normalize_property_type(text, expected):
    assert p.normalize_property_type(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("only in my name", "sole"), ("soul owner", "sole"), ("sole owner", "sole"), ("akela hoon", "sole"),
    ("joint with my brother", "joint"), ("joint with wife", "joint"), ("family property", "joint"),
    ("with my partner", "joint"), ("yes", None), ("sole but my wife is also on the papers", None),
])
def test_normalize_ownership(text, expected):
    assert p.normalize_ownership(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("comes in my bank account", "bank"), ("UPI and NEFT", "bank"), ("salary credit", "bank"),
    ("it's all cash", "cash"), ("nakad mein milta hai", "cash"), ("cache", "cash"),
    ("some bank some cash", "mixed"), ("hmm not sure", None),
])
def test_normalize_income_mode(text, expected):
    assert p.normalize_income_mode(text) == expected


@pytest.mark.parametrize("text,expected", [
    ("I'm salaried", "salaried"), ("I have a private job", "salaried"), ("naukri karta hoon", "salaried"),
    ("I run my own business", "self_employed"), ("I'm a doctor", "self_employed"), ("self employed", "self_employed"),
    ("freelance consultant", "self_employed"), ("I have a job and a small business", "both"),
    ("I'm retired, living on pension", "other"), ("housewife", "other"), ("hmm", None),
])
def test_normalize_occupation(text, expected):
    assert p.normalize_occupation(text) == expected


@pytest.mark.parametrize("text", [
    "there's already a home loan running on this flat", "my property is mortgaged with SBI",
    "I want to reduce my current EMI", "meri EMI kam karni hai", "I want a balance transfer",
    "loan transfer karna hai", "I have an existing loan on the property", "property girvi hai",
    "I want a top-up on my existing home loan",
])
def test_transfer_signal_positive(text):
    assert p.detect_transfer_signal(text)


@pytest.mark.parametrize("text", [
    "I have a car loan EMI running", "I have a personal loan", "a credit card bill each month",
    "it's a flat, sole owner", "nothing, no loan at all", "I want 40 lakh",
])
def test_transfer_signal_negative(text):
    assert not p.detect_transfer_signal(text)
