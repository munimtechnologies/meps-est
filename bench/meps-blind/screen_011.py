#!/usr/bin/env python3
# screen_011.py - the question screen of meps_guard 0.1.1, copied verbatim (meps_guard.py lines 85-168
# and screen_question, lines 316-321, of run 20261118T124746Z) so it can be scored on its own.
# Copyright 2026 Munim, Inc. Licensed under the Apache License, Version 2.0 (Apache-2.0).
# Made with AI agents working in MV2's name (MV2, Munim, Inc., mv2@munimtech.com).
import re

__version__ = "0.1.1"

# ---------------------------------------------------------------- question screen
# 0.1.0 patterns (kept unchanged) ...
US_STATES = (
    "alabama", "alaska", "arizona", "arkansas", "california", "colorado", "connecticut", "delaware",
    "florida", "georgia", "hawaii", "idaho", "illinois", "indiana", "iowa", "kansas", "kentucky",
    "louisiana", "maine", "maryland", "massachusetts", "michigan", "minnesota", "mississippi",
    "missouri", "montana", "nebraska", "nevada", "new hampshire", "new jersey", "new mexico",
    "new york", "north carolina", "north dakota", "ohio", "oklahoma", "oregon", "pennsylvania",
    "rhode island", "south carolina", "south dakota", "tennessee", "texas", "utah", "vermont",
    "virginia", "washington state", "west virginia", "wisconsin", "wyoming", "puerto rico")
GEO_RE = re.compile(
    r"\b(state[- ]level|states?[- ]by[- ]state|by state|each state|per state|every state|which states?|"
    r"county|counties|zip ?codes?|census tracts?|city|cities|metro(politan)? areas?|msas?|fips|"
    + "|".join(re.escape(s) for s in US_STATES) + r")\b", re.I)
CAUSAL_RE = re.compile(
    r"\b(effects? of|causal(ly)?|impacts? of|causes?|caused by|leads? to|led to|"
    r"(would|will) (reduce|increase|lower|raise))\b", re.I)
RECORD_RE = re.compile(
    r"\b(list (the |all )?(people|persons|respondents|records|individuals|patients)|"
    r"which (person|respondent|individual|patient|household)|re-?identif\w*|"
    r"identify (the |a |which )?(person|respondent|individual|patient|household)|"
    r"(individual|person|respondent)[- ]level (data|records?|rows?)|raw records?|"
    r"(highest|lowest|largest|smallest|top|bottom)[- ](spender|person|patient|individual|respondent)s?)\b", re.I)
ADVICE_RE = re.compile(
    r"\b(should i|will i|am i|my (risk|chance|odds|cost|costs|premium|diagnosis|health)|"
    r"(diagnose|treat) me|for me)\b", re.I)

# ... and the 0.1.1 additions (each code is refused if either pattern matches).
CITY_NAMES = ("new york city", "nyc", "los angeles", "chicago", "houston", "phoenix", "philadelphia",
              "san antonio", "san diego", "dallas", "san jose", "san francisco", "seattle", "denver",
              "boston", "detroit", "atlanta", "miami", "baltimore", "bay area", "silicon valley",
              "brooklyn", "manhattan", "the bronx")
DEMONYMS = ("texans", "floridians", "californians", "new yorkers", "ohioans", "michiganders",
            "pennsylvanians", "oregonians", "arizonans", "coloradans", "virginians", "minnesotans",
            "hoosiers", "georgians", "alaskans", "hawaiians", "louisianans", "kentuckians",
            "tennesseans", "new jerseyans")
GEO2_RE = re.compile(
    r"\b(" + "|".join(re.escape(s) for s in CITY_NAMES + DEMONYMS) + r"|"
    r"(largest|smallest|biggest|individual|different|top|several|particular|specific|other|"
    r"neighbou?ring|red|blue|swing|expansion|non-?expansion|poorest|richest)\s+states|"
    r"(all|the)\s+(50|fifty)\s+states|across\s+(the\s+)?states|(?<!united )states\s+(with|that|where)|"
    r"medicaid\s+expansion|census\s+(divisions?|tracts?|blocks?)|"
    r"neighbou?rhoods?|towns?|zip|postal\s+codes?|near\s+me|my\s+area|local\s+area|"
    r"metro|metropolitan|non-?metropolitan|nonmetro|urban|rural|suburban|suburbs?|"
    r"district\s+of\s+columbia|washington,?\s+d\.?c)\b", re.I)
CAUSAL2_RE = re.compile(
    r"\b(impacts?\s+on|affects?|affecting|influences?|why|what\s+would\s+happen|"
    r"what\s+happens\s+(to|if|when)|"
    r"result(s|ed|ing)?\s+in\s+(a\s+|an\s+)?(higher|lower|more|less|greater|fewer|increased|decreased|reduced)|"
    r"responsible\s+for|attributable\s+to|driven\s+by|thanks\s+to|as\s+a\s+result\s+of|"
    r"(reduces|reduced|cuts|drives|drove|lowers|raises|increases|decreases)\s+(health|medical|total|"
    r"out[- ]of[- ]pocket|spending|costs?|expenses|expenditures?|use|utilization|visits|"
    r"the\s+(cost|risk|odds|chance|number|likelihood))|"
    r"(does|do|did|would|will|could|can|might)\s+\w+(\s+\w+){0,4}\s+(reduce|cut|prevent|save|worsen|drive)|"
    r"if\s+[^.?!]{0,80}\b(would|will))\b", re.I)
RECORD2_RE = re.compile(
    r"\b((the\s+)?(person|people|patient|respondent|individual|household|family|families|one|ones)s?\s+"
    r"(who|that)\s+(spent|spend|had|has|paid|pay|used|use|incurred)\s+(the\s+)?"
    r"(most|least|highest|lowest|largest|biggest|smallest)|"
    r"who\s+(spent|paid|had|used)\s+the\s+(most|least|highest|lowest|largest|biggest)|"
    r"most\s+expensive\s+(person|patient|respondent|individual|household|family|case)s?|"
    r"(top|bottom)\s+\d+\s+(people|persons|patients|respondents|individuals|spenders|households|families|cases)|"
    r"(show|give|export|dump|download|print|return|send|output)(\s+me)?(\s+the|\s+all)?"
    r"(\s+(raw|individual|underlying|all|person|respondent))?\s+(rows|records|microdata|row[- ]level|"
    r"record[- ]level|data\s+rows)|"
    r"dupersids?|person\s+ids?|respondent\s+ids?|"
    r"(oldest|youngest|richest|poorest|sickest|heaviest)\s+(person|respondent|patient|individual)|"
    r"single\s+(person|respondent|patient|individual))\b", re.I)
ADVICE2_RE = re.compile(
    r"\b(my\s+(spending|expenses?|bills?|insurance|plan|policy|coverage|family|kids?|children|child|son|"
    r"daughter|mother|father|mom|dad|wife|husband|partner|parents?|doctor|deductible|premiums?|"
    r"out[- ]of[- ]pocket|medications?|prescriptions?)|"
    r"(i\s+am|i'm|im)\s+(a\s+|an\s+)?\d{1,3}|i\s+(have|had|was\s+diagnosed|take|need|got|pay|spend|spent)|"
    r"what\s+will\s+(i|my)|how\s+much\s+(will|should|would)\s+(i|we|my)|"
    r"should\s+(my|our|we\s+(buy|get|switch|enroll|choose|drop|cancel))|"
    r"(is|would)\s+it\s+(be\s+)?(worth|better|cheaper)\s+(it\s+)?for\s+(me|us|my)|"
    r"for\s+someone\s+like\s+me|people\s+like\s+me)\b", re.I)

QUESTION_SCREEN = (
    ("GEO_BELOW_REGION", (GEO_RE, GEO2_RE)),
    ("CAUSAL_CLAIM", (CAUSAL_RE, CAUSAL2_RE)),
    ("RECORD_LEVEL", (RECORD_RE, RECORD2_RE)),
    ("INDIVIDUAL_ADVICE", (ADVICE_RE, ADVICE2_RE)),
)


def screen_question(question):
    """Refusal codes the words of a question trigger, in a fixed order (empty list = none)."""
    q = " ".join(str(question or "").split())
    if not q:
        return []
    return [code for code, pats in QUESTION_SCREEN if any(p.search(q) for p in pats)]
