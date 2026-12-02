#!/usr/bin/env python3
# meps_screen.py - question screen 0.1.2 for meps_guard (CANDIDATE; not yet blind-tested).
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
"""0.1.2 = the 0.1.1 screen (screen_011.py, unchanged) plus one more pattern per code, and one
narrowing of a 0.1.1 record-level pattern.

These additions were written AFTER the blind set blind_questions.json was scored by hand against
0.1.1, so 0.1.2's score on that set is in-sample and says nothing about generalization. 0.1.2 must
be scored on a NEW held-out set written before this file is read (job meps-blind2).

Deliberately NOT added: 'because (of)' and 'due to'. MEPS itself asks people for reasons
("delayed care because of cost", "work missed due to illness"), so these words are descriptive in
many legitimate questions; the blind item c07 ("Because of high deductibles, how much more ...")
stays a known miss and is left to the answer verifier (meps_verify), which checks the wording of the
answer rather than the question.
"""
import re

import screen_011 as s011

__version__ = "0.1.2"

# 0.1.1's "who paid the largest ..." record pattern also refused a payer question
# ("Who paid the largest share of hospital costs: private insurance, Medicare or Medicaid?").
# 0.1.2: not when the next word is share/portion/percent/... (a payer or group share, not a person).
_SHARE_LA = r"(?!\s+(share|shares|portion|part|fraction|percent|percentage|proportion)\b)"
_ALT1 = r"(most|least|highest|lowest|largest|biggest|smallest)|"
_ALT2 = r"who\s+(spent|paid|had|used)\s+the\s+(most|least|highest|lowest|largest|biggest)|"


def _narrow_record2(pattern):
    if pattern.count(_ALT1) != 1 or pattern.count(_ALT2) != 1:
        raise RuntimeError("screen_011.RECORD2_RE changed; the 0.1.2 narrowing no longer applies")
    pattern = pattern.replace(_ALT1, _ALT1[:-1] + _SHARE_LA + "|")
    return pattern.replace(_ALT2, _ALT2[:-1] + _SHARE_LA + "|")


RECORD2_RE = re.compile(_narrow_record2(s011.RECORD2_RE.pattern), re.I)

# Sub-regional areas that are not Census regions (Census divisions included), and Spanish geography.
# Bare "Pacific" is NOT used: "Pacific Islander" is a MEPS race category.
GEO3_RE = re.compile(
    r"\b(pacific\s+northwest|north\s*west(ern)?\s+states|appalachia\w*|new\s+england|mid-?\s?atlantic|"
    r"middle\s+atlantic|deep\s+south|rust\s+belt|sun\s*belt|bible\s+belt|great\s+plains|"
    r"great\s+lakes\s+(states|region)|gulf\s+coast|(east|west)\s+coast|mountain\s+(division|states|west)|"
    r"(east|west)\s+(north|south)\s+central|countryside|tribal\s+(lands?|areas?|nations?)|"
    r"indian\s+reservations?|provinces?|territor(y|ies)|ciudad(es)?|condados?|estado\s+de|"
    r"zonas?\s+(rurales|rural|urbanas?))\b", re.I)

# Causal wording 0.1.1 missed: generic-present or conditional verbs of change ("does X increase Y",
# "would spending fall"), "drives up", "as a result", adjustment/decomposition language, "prove",
# "saves money", counterfactual "if everyone ...", Spanish "provoca"/"efecto de". Past "did ... increase"
# is NOT included: "How did total spending increase between 2019 and 2022?" is a descriptive trend.
CAUSAL3_RE = re.compile(
    r"\b((does|do|would|will|could|can|might)\s+\w+(\s+[\w'-]+){0,4}\s+"
    r"(increase|raise|decrease|boost|improve|worsen|fall|rise|go\s+up|go\s+down)|"
    r"(drives?|drove|push(es|ed)?)\s+(up|down)|as\s+a\s+result|controlling\s+for|adjusting\s+for|"
    r"holding\s+[\w\s'-]{1,40}\s+constant|isolat(e|es|ed|ing)\s+the|net\s+of|contribution\s+of|"
    r"proves?|proved|proven|proof\s+that|saves?\s+(money|lives|costs?)|"
    r"if\s+(everyone|everybody|nobody|no\s+one|someone|somebody|people|they|all)|"
    r"provoca\w*|efectos?\s+de)\b", re.I)

# Record-level wording 0.1.1 missed: extremes (max/min), "list/find/tell me about ... <person word>",
# "biggest spender", "top value", "dump", "every observation", identifiers, Spanish "registros".
RECORD3_RE = re.compile(
    r"\b(max(imum)?|min(imum)?|"
    r"(list|name|find|locate|pull|describe|profile|tell\s+me\s+about)\s+(me\s+)?"
    r"((the|a|an|that|this|each|every|all)\s+)?((\d+|one|ten|single|specific|particular)\s+)?([\w'-]+\s+)?"
    r"(person|people|respondents?|individuals?|patients?|households?|famil(y|ies)|wom[ae]n|m[ae]n|"
    r"child|children|spenders?)|"
    r"(single\s+)?(biggest|largest|highest|top)\s+(single\s+)?(spender|user|utilizer)s?|"
    r"(top|max|maximum|min|minimum|single\s+highest|single\s+largest)\s+(values?|amounts?|observations?|"
    r"bills?|claims?)|"
    r"dump|(every|each|all)\s+(observations?|records?|rows?)|observations?\s+(where|with|for)|"
    r"identifiers?|(household|family|person|respondent|patient)\s+ids?|"
    r"registros?|microdatos)\b", re.I)

# First-person advice wording 0.1.1 missed: "I should", "like me", "in my situation", "cost me",
# "put me on", "I just got ...", more "my ..." nouns, Spanish "debería", "mi familia", "me conviene".
ADVICE3_RE = re.compile(
    r"\b(i\s+(should|must|ought)|like\s+me|in\s+my\s+(situation|position|shoes|case)|"
    r"(cost|costs|charge|bill|put|treat|advise|cover|insure)\s+(me|us)|"
    r"i\s+(just|recently|already|currently|now)\s+(got|was|have|had|need|am)|"
    r"my\s+(situation|case|condition|age|income|job|employer|budget|own)|"
    r"deber[ií]a\w*|mi\s+(familia|seguro|plan|hijos?|hijas?|madre|padre|esposo|esposa|salud)|me\s+conviene)\b",
    re.I)

QUESTION_SCREEN = (
    ("GEO_BELOW_REGION", (s011.GEO_RE, s011.GEO2_RE, GEO3_RE)),
    ("CAUSAL_CLAIM", (s011.CAUSAL_RE, s011.CAUSAL2_RE, CAUSAL3_RE)),
    ("RECORD_LEVEL", (s011.RECORD_RE, RECORD2_RE, RECORD3_RE)),
    ("INDIVIDUAL_ADVICE", (s011.ADVICE_RE, s011.ADVICE2_RE, ADVICE3_RE)),
)


def screen_question(question):
    """Refusal codes the words of a question trigger, in a fixed order (empty list = none)."""
    q = " ".join(str(question or "").split())
    if not q:
        return []
    return [code for code, pats in QUESTION_SCREEN if any(p.search(q) for p in pats)]
