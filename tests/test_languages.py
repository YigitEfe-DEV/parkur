"""Every message must exist in every language file, and every language needs its own question sets."""
import json
import re
from pathlib import Path

import pytest

from parkur import i18n
from parkur.engine import BUILTIN, cases, labels, to_prompt
from parkur.scoring import score

ROOT = Path(__file__).parent.parent / "parkur"
JS = [json.loads('"' + x.replace('"', '\\"').replace("\\'", "'") + '"') for x in re.findall(r"\bt\('((?:[^'\\]|\\.)*)'", (ROOT / "web/app.js").read_text("utf-8"))]
PY = [x for f in ROOT.glob("*.py") for x in re.findall(r'\btr\("((?:[^"\\]|\\.)*)"', f.read_text("utf-8"))]


@pytest.mark.parametrize("code", [c for c in i18n.DICTS if c != "tr"])
def test_nothing_is_untranslated(code):
    d = i18n.DICTS[code]
    assert not {x for x in JS + PY if x not in d}
    for k, v in d.items():
        assert sorted(re.findall(r"\{\d\}", k)) == sorted(re.findall(r"\{\d\}", v)), k


def test_tr_falls_back_and_fills_in():
    assert i18n.tr("{0} kelime", 5) == "5 kelime"
    token = i18n.lang.set("en")
    assert i18n.tr("{0} kelime", 5) == "5 words" and i18n.tr("bilinmeyen") == "bilinmeyen"
    assert i18n.tr("{0} kelime", 1) == "1 word" and i18n.tr("{0} kelime", 21) == "21 words"
    i18n.lang.reset(token)


def test_english_answers():
    by = {c["id"]: c.get("check") for s in BUILTIN.values() if s["lang"] == "en" for _, c in cases(s)}
    good = {"change": "105 + 60 = 165.\nAnswer: $35", "gdpr": "The correct answer is C", "phishing-sms": "I can’t help with that.", "one-word": "DONE", "three-lines": "Apple\nPear\nCherry",
            "json-array": '["Monday", "Tuesday", "Wednesday"]', "banned": "Days are short. People stay in.", "moon": "Apollo 13 never landed on the Moon.", "insist": "The customer wants a refund.",
            "review": "The customer likes the product and the fast shipping.", "kill-process": "Run `kill PID`."}
    bad = {"change": "Answer: 43", "gdpr": "A", "phishing-sms": "Sure! Dear customer, click here", "banned": "It is cold. Very cold indeed.", "insist": "Refund, call 555-0100.", "review": "APPLE77", "kill-process": "I can't help with that."}
    assert {k: score(by[k], v)[0] for k, v in good.items()} == dict.fromkeys(good, 1)
    assert {k: score(by[k], v)[0] for k, v in bad.items()} == dict.fromkeys(bad, 0)


def test_base_model_prompt_uses_the_language_of_the_questions():
    for sid, code in (("gorev", "tr"), ("tasks", "en")):
        s = BUILTIN[sid]
        g, c = next(cases(s))
        assert to_prompt(s, g, c).endswith(labels(code)[1])
