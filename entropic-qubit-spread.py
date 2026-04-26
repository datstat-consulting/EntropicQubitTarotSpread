#!/usr/bin/env python3
"""
General High-Entropy Qubit Tarot

Use this for any question, theme, decision, dream, conflict, project, relationship,
creative problem, or psychic pattern.

It draws tarot cards, assigns each card a simulated qubit state, collapses it into
upright/reversed, and reports entropy as a measure of ambiguity.

|0⟩ = upright
|1⟩ = reversed

High entropy  ≈ unresolved / ambiguous / liminal signal
Low entropy   ≈ sharp / collapsed / decisive signal
"""

import math
import secrets
from dataclasses import dataclass
from typing import List, Optional

rng = secrets.SystemRandom()

MAJORS = [
    "The Fool", "The Magician", "The High Priestess", "The Empress", "The Emperor",
    "The Hierophant", "The Lovers", "The Chariot", "Strength", "The Hermit",
    "Wheel of Fortune", "Justice", "The Hanged Man", "Death", "Temperance",
    "The Devil", "The Tower", "The Star", "The Moon", "The Sun",
    "Judgement", "The World"
]

SUITS = ["Wands", "Cups", "Swords", "Pentacles"]

RANKS = [
    "Ace", "Two", "Three", "Four", "Five",
    "Six", "Seven", "Eight", "Nine", "Ten",
    "Page", "Knight", "Queen", "King"
]

DECK = MAJORS + [f"{rank} of {suit}" for suit in SUITS for rank in RANKS]

DEFAULT_POSITIONS = [
    "Surface form",
    "Hidden charge",
    "What attracts you",
    "What repels you",
    "What you are protecting",
    "What you are avoiding",
    "What wants expression",
    "What wants discipline",
    "The old pattern",
    "The new possibility",
    "The cost",
    "The gift",
    "How to relate to this cleanly",
]


@dataclass
class QubitTarotCard:
    index: int
    position: str
    card: str
    orientation: str
    p_upright: float
    p_reversed: float
    theta: float
    phi: float
    entropy_bits: float
    state: str


def binary_entropy(p: float) -> float:
    """Shannon entropy for a binary probability."""
    if p <= 0.0 or p >= 1.0:
        return 0.0
    return -(p * math.log2(p) + (1.0 - p) * math.log2(1.0 - p))


def random_qubit_probability() -> float:
    """
    Produces a mixed probability distribution.

    collapsed:
        probability near 0 or 1
        means the signal is sharp

    ambivalent:
        probability near 0.5
        means the signal is unresolved

    wild:
        probability can land anywhere
        means the signal is chaotic or unstable
    """
    mode = rng.choice(["collapsed", "ambivalent", "wild"])

    if mode == "collapsed":
        a = rng.uniform(0.15, 0.9)
        b = rng.uniform(3.0, 12.0)
        p = rng.betavariate(a, b)
        if rng.random() < 0.5:
            p = 1.0 - p

    elif mode == "ambivalent":
        a = rng.uniform(5.0, 20.0)
        b = rng.uniform(5.0, 20.0)
        p = rng.betavariate(a, b)

    else:
        a = rng.uniform(0.25, 3.5)
        b = rng.uniform(0.25, 3.5)
        p = rng.betavariate(a, b)

    return max(1e-9, min(1.0 - 1e-9, p))


def make_qubit_state(p_upright: float) -> tuple[float, float, str]:
    """
    Qubit parameterization:

    |ψ⟩ = cos(θ/2)|0⟩ + e^(iφ) sin(θ/2)|1⟩

    where:
        |0⟩ = upright
        |1⟩ = reversed
    """
    theta = 2.0 * math.acos(math.sqrt(p_upright))
    phi = rng.uniform(0.0, 2.0 * math.pi)

    amp0 = math.sqrt(p_upright)
    amp1 = math.sqrt(1.0 - p_upright)

    state = f"|ψ⟩ = {amp0:.4f}|0⟩ + e^(i{phi:.4f}) {amp1:.4f}|1⟩"

    return theta, phi, state


def draw_qubit_tarot(
    theme: str,
    positions: Optional[List[str]] = None,
    card_count: Optional[int] = None,
) -> tuple[str, str, List[QubitTarotCard]]:
    """
    Draw a qubit tarot spread.

    Args:
        theme:
            The question or subject of the reading.

        positions:
            Optional list of spread positions.
            Example:
                [
                    "What is obvious?",
                    "What is hidden?",
                    "What should I do?",
                ]

        card_count:
            Optional number of cards.
            If positions are provided, this is ignored.
            If neither positions nor card_count are provided, DEFAULT_POSITIONS is used.

    Returns:
        entropy_tag, theme, spread
    """
    entropy_tag = secrets.token_hex(16)

    if positions is None:
        if card_count is None:
            positions = DEFAULT_POSITIONS[:]
        else:
            positions = [f"Card {i}" for i in range(1, card_count + 1)]

    if len(positions) > len(DECK):
        raise ValueError("Too many positions. Tarot deck only has 78 cards.")

    deck = DECK[:]
    rng.shuffle(deck)

    spread = []

    for index, position in enumerate(positions, start=1):
        card = deck.pop()

        p_up = random_qubit_probability()
        p_rev = 1.0 - p_up

        orientation = "upright" if rng.random() < p_up else "reversed"

        theta, phi, state = make_qubit_state(p_up)
        entropy = binary_entropy(p_up)

        spread.append(
            QubitTarotCard(
                index=index,
                position=position,
                card=card,
                orientation=orientation,
                p_upright=p_up,
                p_reversed=p_rev,
                theta=theta,
                phi=phi,
                entropy_bits=entropy,
                state=state,
            )
        )

    return entropy_tag, theme, spread


def print_spread(entropy_tag: str, theme: str, spread: List[QubitTarotCard]) -> None:
    print(f"Theme: {theme}")
    print(f"Entropy tag: {entropy_tag}")
    print()

    print("| # | Position | Card | Orientation | P(up) | P(rev) | Entropy | Qubit state |")
    print("|---:|---|---|---|---:|---:|---:|---|")

    for q in spread:
        print(
            f"| {q.index} "
            f"| {q.position} "
            f"| {q.card} "
            f"| {q.orientation} "
            f"| {q.p_upright:.6f} "
            f"| {q.p_reversed:.6f} "
            f"| {q.entropy_bits:.4f} "
            f"| `{q.state}` |"
        )

    print()
    print("Legend:")
    print("|0⟩ = upright")
    print("|1⟩ = reversed")
    print("Entropy near 1.0 = ambiguity, unresolvedness, psychic superposition")
    print("Entropy near 0.0 = sharp pressure, collapse, decisive signal")


def quick_read(spread: List[QubitTarotCard]) -> None:
    """
    Prints a short diagnostic summary based on entropy.

    This does not interpret the tarot meanings.
    It only tells you where the spread is sharp or ambiguous.
    """
    sharp = sorted(spread, key=lambda q: q.entropy_bits)[:3]
    ambiguous = sorted(spread, key=lambda q: q.entropy_bits, reverse=True)[:3]

    print()
    print("Sharpest signals:")
    for q in sharp:
        print(f"- {q.position}: {q.card} {q.orientation} | entropy={q.entropy_bits:.4f}")

    print()
    print("Most ambiguous signals:")
    for q in ambiguous:
        print(f"- {q.position}: {q.card} {q.orientation} | entropy={q.entropy_bits:.4f}")