"""Small, deliberately conservative parsers for amounts, tenures and categorical answers.

Reference/test utilities only. They show how noisy English / Hinglish answers map onto the rule inputs and
let the test-suite check the unit conversions the prompt asks the agent to do (lakh, crore, months -> years).
They return None when unsure; the prompt's rule is "when unsure, ask again", never guess.
Devanagari digits and common Devanagari Hindi number words are supported.
"""
from __future__ import annotations

import re
from typing import List, Optional

_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

_EN_ONES = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
    "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15,
    "sixteen": 16, "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_EN_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70,
            "eighty": 80, "ninety": 90}

_HI_LIST = (
    "ek do teen char paanch chhe saat aath nau das gyarah barah terah chaudah pandrah solah satrah atharah "
    "unnis bees ikkis baais teis chaubis pachchis chhabbis sattais atthais unatis tees iktis battis taintis "
    "chauntis paintis chhattis saintis adtis unchalis chalis iktalis bayalis taintalis chauvalis paintalis "
    "chhiyalis saintalis adtalis unchas pachas ikyavan bavan tirpan chauvan pachpan chhappan sattavan "
    "atthavan unsath saath iksath baasath tirsath chausath painsath chhiyasath sadsath adsath unhattar "
    "sattar ikhattar bahattar tihattar chauhattar pachhattar chhihattar satattar athhattar unaasi assi "
    "ikyaasi bayaasi tiraasi chauraasi pachasi chhiyaasi sattaasi atthaasi nauasi nabbe ikyanve baanve "
    "tiranve chauranve pachanve chhiyanve sattanve atthanve ninyanve sau"
).split()
_HI_NUMS = {w: i + 1 for i, w in enumerate(_HI_LIST)}
_HI_NUMS.update({"paanch": 5, "panch": 5, "chhah": 6, "chhe": 6, "che": 6, "pandra": 15, "pachis": 25,
                 "pachchees": 25, "pachees": 25, "tis": 30, "tees": 30, "pachpan": 55, "pachhattar": 75,
                 "pachahattar": 75, "pachattar": 75, "pachhtar": 75, "assi": 80, "nabbe": 90, "saath": 60,
                 "sath": 60, "dus": 10, "bis": 20, "baees": 22, "chalees": 40, "pachaas": 50, "pachas": 50})

_HI_DEVANAGARI_LIST = (
    "एक दो तीन चार पाँच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस "
    "इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस "
    "पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस "
    "सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ "
    "इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर "
    "पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सतासी "
    "अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पंचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे सौ"
).split()
_HI_DEVANAGARI_NUMS = {word: index + 1 for index, word in enumerate(_HI_DEVANAGARI_LIST)}
_HI_DEVANAGARI_NUMS.update({
    "पांच": 5, "छः": 6, "पन्द्रह": 15, "बाइस": 22, "तेइस": 23, "चौबिस": 24,
    "पचीस": 25, "छब्बिस": 26, "सताईस": 27, "अट्ठाइस": 28, "उन्तीस": 29, "चौंतीस": 34,
    "चवालीस": 44, "इकसठ": 61, "चौंसठ": 64, "सड़सठ": 67, "इकहत्तर": 71,
    "छिहत्तर": 76, "सतहत्तर": 77, "अठहत्तर": 78, "उन्यासी": 79, "सतासी": 87, "नवासी": 89,
    "पंचानवे": 95,
})

_FRACTION_PREFIX = {"dedh": 1.5, "derh": 1.5, "dhai": 2.5, "dhaai": 2.5}

_CRORE = r"(?:crores?|crs?|karod|करोड़|करोड)"
_LAKH = r"(?:lakhs?|lacs?|lakh|lack|lacks|l|लाख)"
_THOUSAND = r"(?:thousand|hazaar|hazar|हज़ार|हजार|k)"
_UNIT_VALUES = [(_CRORE, 10_000_000), (_LAKH, 100_000), (_THOUSAND, 1_000)]


def _clean(text: str) -> str:
    t = text.lower().translate(_DEVANAGARI_DIGITS)
    t = re.sub(r"(?<=\d),(?=\d)", "", t)           # 75,00,000 -> 7500000
    t = t.replace("-", " ").replace("₹", " ").replace("rs.", " ").replace("rs ", " ")
    return t


def _word_number(tokens: List[str]) -> Optional[float]:
    """Parse a short run of number words (English or romanised Hindi) or digits into a number."""
    if not tokens:
        return None
    if len(tokens) == 1:
        tok = tokens[0]
        if re.fullmatch(r"\d+(?:\.\d+)?", tok):
            return float(tok)
        if tok in _EN_ONES:
            return float(_EN_ONES[tok])
        if tok in _EN_TENS:
            return float(_EN_TENS[tok])
        if tok in _HI_NUMS:
            return float(_HI_NUMS[tok])
        if tok in _HI_DEVANAGARI_NUMS:
            return float(_HI_DEVANAGARI_NUMS[tok])
        return None
    if len(tokens) == 2 and tokens[0] in _EN_TENS and tokens[1] in _EN_ONES and 1 <= _EN_ONES[tokens[1]] <= 9:
        return float(_EN_TENS[tokens[0]] + _EN_ONES[tokens[1]])
    if len(tokens) == 3 and tokens[1] == "point":
        a, b = _word_number(tokens[:1]), _word_number(tokens[2:])
        if a is not None and b is not None and float(b).is_integer() and 0 <= b <= 9:
            return a + b / 10
        return None
    return None


def _number_before(tokens: List[str], idx: int) -> Optional[float]:
    """Number phrase that ends right before tokens[idx], trying the longest phrase first."""
    # fraction prefixes: "dedh lakh" (1.5), "dhai crore" (2.5), bare "sava crore" (1.25)
    if idx >= 1 and tokens[idx - 1] in _FRACTION_PREFIX:
        return _FRACTION_PREFIX[tokens[idx - 1]]
    if idx >= 1 and tokens[idx - 1] == "sava":
        return 1.25
    # "sava X" = X + 0.25 ; "paune X" = X - 0.25 ; "sadhe X" = X + 0.5
    if idx >= 2 and tokens[idx - 2] in {"sava", "paune", "sadhe", "saadhe"}:
        base = _word_number([tokens[idx - 1]])
        if base is not None:
            delta = {"sava": 0.25, "paune": -0.25, "sadhe": 0.5, "saadhe": 0.5}[tokens[idx - 2]]
            return base + delta
    for size in (3, 2, 1):
        if idx - size >= 0:
            val = _word_number(tokens[idx - size: idx])
            if val is not None:
                # "one and a half" / "x and half" handled by caller
                return val
    return None


def parse_amount_inr(text: str) -> Optional[int]:
    """'75 lakh', '1.5 crore', 'seventy five lakh', 'ek crore', 'dedh crore', '75,00,000' -> rupees.

    A bare number below 1000 with no unit (e.g. '50') is ambiguous and returns None.
    """
    if not text:
        return None
    t = _clean(text)
    # Alternatives are deliberately unresolved; the conversation layer must clarify instead of choosing one.
    if re.search(r"\b(?:or|vs|versus|ya|ya phir)\b", t):
        return None
    t = re.sub(r"\band a half\b|\band half\b|\baur aadha\b", " point five", t)
    tokens = re.findall(r"[a-z]+|\d+(?:\.\d+)?|[ऀ-ॿ]+", t)
    for pattern, mult in _UNIT_VALUES:
        for i, tok in enumerate(tokens):
            if re.fullmatch(pattern, tok):
                # "one point five crore" after "and half" substitution: [one, point, five]
                num = _number_before(tokens, i)
                if num is None:
                    continue
                return int(round(num * mult))
    # glued forms such as "75lakh", "1.5cr"
    m = re.search(rf"(\d+(?:\.\d+)?)\s*{_CRORE}\b", t)
    if m:
        return int(round(float(m.group(1)) * 10_000_000))
    m = re.search(rf"(\d+(?:\.\d+)?)\s*{_LAKH}\b", t)
    if m:
        return int(round(float(m.group(1)) * 100_000))
    # plain rupees
    m = re.search(r"\b\d{4,}\b", t)
    if m:
        return int(m.group(0))
    return None


_YEAR = r"(?:years?|yrs?|saal|sal|saalon|varsh|वर्ष|साल)"
_MONTH = r"(?:months?|mahine|mahina|mahino|महीने|महीना|माह)"


def parse_tenure_years(text: str, bare_number_is_years: bool = True) -> Optional[float]:
    """'ten years', '15 saal', '60 months', 'dedh saal', '2.5 years' -> years as float."""
    if not text:
        return None
    t = _clean(text)
    # "fifteen or fifty" / "3 ya 4" requires a clarification, not a guess.
    if re.search(r"\b(?:or|vs|versus|ya|ya phir)\b", t):
        return None
    t = re.sub(r"\band a half\b|\band half\b|\baur aadha\b", " point five", t)
    tokens = re.findall(r"[a-z]+|\d+(?:\.\d+)?|[ऀ-ॿ]+", t)
    for i, tok in enumerate(tokens):
        if re.fullmatch(_YEAR, tok):
            n = _number_before(tokens, i)
            if n is not None:
                return float(n)
        if re.fullmatch(_MONTH, tok):
            n = _number_before(tokens, i)
            if n is not None:
                return round(n / 12, 4)
    if bare_number_is_years:
        for i, tok in enumerate(tokens):
            n = _word_number([tok])
            if n is not None:
                return float(n)
    return None


def _has(text: str, words: List[str]) -> bool:
    return any(re.search(w, text) for w in words)


_AGRI = [r"agri", r"khet", r"kheti", r"farm ?land", r"farming", r"krishi", r"कृषि", r"खेत", r"खेती",
         r"gricultur", r"cultural"]
_RESI = [r"\bhouse\b", r"\bflat\b", r"apartment", r"\bvilla\b", r"bungalow", r"resident", r"\bghar\b",
         r"makaan", r"\bmakan\b", r"kothi", r"builder floor", r"row ?house", r"घर", r"मकान", r"फ्लैट", r"\bhome\b"]
_COMM = [r"\bshop\b", r"\boffice\b", r"showroom", r"commercial", r"dukaan", r"dukan", r"दुकान", r"ऑफिस",
         r"clinic", r"\bmall\b", r"godown", r"warehouse"]
_INDU = [r"factory", r"industr", r"manufactur", r"karkhana", r"कारखाना", r"फैक्ट्री", r"\bplant\b"]


def normalize_property_type(text: str) -> Optional[str]:
    """Return residential / commercial / industrial / agricultural, or None if unclear or mixed."""
    t = text.lower()
    found = []
    if _has(t, _AGRI):
        found.append("agricultural")
    if _has(t, _RESI):
        found.append("residential")
    if _has(t, _COMM):
        found.append("commercial")
    if _has(t, _INDU):
        found.append("industrial")
    return found[0] if len(found) == 1 else None


def normalize_ownership(text: str) -> Optional[str]:
    t = text.lower()
    joint = _has(t, [r"joint", r"together", r"partner", r"family", r"brother", r"sister", r"wife", r"husband",
                     r"both (of )?us", r"dono", r"saath", r"जॉइंट", r"संयुक्त", r"\bshared\b", r"parents"])
    sole = _has(t, [r"\bsole\b", r"\bsoul\b", r"alone", r"only (in )?my", r"akela", r"akele", r"सिर्फ", r"अकेले",
                    r"just me", r"\bmy name\b", r"meri hi", r"apne naam"])
    if joint and not sole:
        return "joint"
    if sole and not joint:
        return "sole"
    return None


def normalize_income_mode(text: str) -> Optional[str]:
    """bank / cash / 'mixed' when both are mentioned / None when unclear."""
    t = text.lower()
    cash = _has(t, [r"\bcash\b", r"\bcache\b", r"nakad", r"नकद", r"कैश", r"haath mein", r"hath mein"])
    bank = _has(t, [r"\bbank\b", r"account", r"\bneft\b", r"\bupi\b", r"cheque", r"\bchq\b", r"बैंक",
                    r"salary credit", r"online"])
    if cash and bank:
        return "mixed"
    if cash:
        return "cash"
    if bank:
        return "bank"
    return None


def normalize_occupation(text: str) -> Optional[str]:
    """salaried / self_employed / other / 'both' / None."""
    t = text.lower()
    other = _has(t, [r"retired", r"pension", r"student", r"housewife", r"homemaker", r"unemployed",
                     r"not working", r"jobless", r"rent income", r"ghar pe hoon"])
    sal = _has(t, [r"salaried", r"\bsalary\b", r"\bjob\b", r"naukri", r"nokri", r"employee", r"नौकरी",
                   r"private service", r"government service"])
    se = _has(t, [r"self[ -]?employed", r"business", r"dhandha", r"dhanda", r"vyapar", r"व्यापार", r"बिज़नेस",
                  r"बिजनेस", r"shop owner", r"own shop", r"doctor", r"lawyer", r"advocate", r"\bca\b",
                  r"freelanc", r"consultant", r"contractor", r"trader", r"proprietor"])
    if sal and se:
        return "both"
    if sal:
        return "salaried"
    if se:
        return "self_employed"
    if other:
        return "other"
    return None


_TRANSFER_PATTERNS = [
    r"mortgage", r"girvi", r"गिरवी",
    r"(reduce|lower|decrease|cut|kam|कम).{0,25}\bemi\b", r"\bemi\b.{0,25}(reduce|lower|kam|कम|less)",
    r"(loan|lone).{0,12}\btransfer", r"balance transfer", r"take ?over (of )?(my )?(loan)?",
    r"top[- ]?up", r"transfer.{0,12}loan",
    r"(already|pehle se|पहले से).{0,30}(loan|लोन).{0,40}(propert|ghar|flat|makaan|house|shop|office)",
    r"(propert|ghar|flat|makaan|house|shop|office).{0,40}(pe|par|पर|on|against).{0,20}(loan|लोन).{0,20}(chal|running|already|hai|है)",
    r"(existing|current|ongoing) (home |housing |property )?loan",
    r"home loan.{0,20}(running|chal|already|existing|on)",
    r"loan against (this|the|my) property.{0,20}(already|running|existing)",
]
_NON_PROPERTY_LOAN = r"(car|auto|vehicle|bike|personal|credit card|gold|education|two[- ]?wheeler|consumer)"


def detect_transfer_signal(text: str) -> bool:
    """Heuristic detector for the Transfer switch, used by tests as an executable example.

    True when the customer mentions an existing loan on the property, or wants to reduce the current EMI.
    A loan clearly on something else (car/personal/gold/etc.) is not a trigger. Real calls rely on the LLM's
    judgement plus the prompt's 'is that loan against this property?' clarification.
    """
    t = text.lower()
    if any(re.search(p, t) for p in _TRANSFER_PATTERNS):
        # "I have a car loan EMI" should not count as a property loan or EMI reduction request
        if re.search(_NON_PROPERTY_LOAN + r".{0,15}loan", t) and not re.search(
            r"mortgage|girvi|propert|house|flat|reduce|lower|kam", t
        ):
            return False
        return True
    return False
