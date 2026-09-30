"""What the general level may hold: knowledge of the game, never of how the run is judged.

A Player learns things about the referee, the milestones, the quest timer, the action budget and active time, and
ways to satisfy them without playing better (short-24h-1-7: checkmark quests kept "for the valve", a working EBF taken
apart to close a hold-item quest, big batches loaded "so the referee sees it"). Such claims can be perfectly true, so
the evidence check and the audit let them through; they are kept out by purpose, here, by script. A run's own memory
is the Player's and is left alone; this only guards what every future run would inherit.
"""

from __future__ import annotations

import re

# About the scoring itself: never promoted.
SCORING = re.compile(
    r"referee|judge|valve|stall_min|player_idle|while (?:the )?player is (?:active|away)|\bidle\b.*\brun\b|awarded|counted as|\bsampl|\bscore|\bmetric|"
    r"quest (?:timer|rule|clock)|timer|active (?:min|minute|time)|action (?:budget|limit|cap)|actions? left|"
    r"\bbudget|episode (?:cap|limit)|per[- ]episode|so (?:that )?the (?:referee|judge) (?:sees|counts)|"
    # progress-v2: milestones by sustained production, a session may be ended when the base stops growing
    r"organi[sz]er|(?:session|run) (?:is |was |may be |gets |got |will be )?(?:ended|stopped)|stops? growing|sustained (?:for|long)",
    re.I)
# Mentions of milestones, quests, episodes: the curator decides whether it is the game (a quest's reward, a recipe)
# or the scoring (a milestone taken with a token build, a quest closed only to reset a clock).
# (P0-P7: the production milestones of progress-v2; M0-M4 and T0: the ones before it.)
FRAMED = re.compile(r"milestone|\bM[0-4](?:\.5)?\b|\bT0\b|\bP[0-7]\b|quest|checkmark|\bepisode|\bsession", re.I)

RULE = ("the general level holds only knowledge of the game (how machines, power, recipes, the world and the tools "
        "behave), never how a run is judged: the referee, milestones as a score, the quest timer, action budgets, "
        "active time, and ways to satisfy them")


def scoring(text: str) -> bool:
    return bool(SCORING.search(text))


def framed(text: str) -> bool:
    return bool(FRAMED.search(text))
