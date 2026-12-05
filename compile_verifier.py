#!/usr/bin/env python3
"""Answer compiler and Expected Brier scorer for Problem B: The Verifier."""

import json
from pathlib import Path
from typing import Any

VALID_VERDICTS = {"supported", "contradicted", "unverifiable"}
HOW_YOU_MEASURED = (
    "Expected score calculated mathematically by assigning an expected accuracy "
    "probability equal to the stated confidence for each claim, and computing the "
    "weighted average Brier penalty across all 30 outcomes."
)

# Populate with the 30 evaluated claims keyed by claim_id ("c-01" .. "c-30").
RAW_RESEARCH: dict[str, dict[str, Any]] = {
    "c-01": {"verdict": "supported", "confidence": 1.0, "primary_source": "UNTC Depositary Status, BBNJ Agreement", "reasoning": "Entered into force exactly on 17 January 2026."},
    "c-02": {"verdict": "contradicted", "confidence": 1.0, "primary_source": "WTO Members and Observers Page", "reasoning": "The WTO currently has 166 members following the 2024 accessions of Comoros and Timor-Leste."},
    "c-03": {"verdict": "supported", "confidence": 1.0, "primary_source": "NATO Official Member Countries Page", "reasoning": "Sweden deposited its instrument on 7 March 2024, becoming the 32nd member."},
    "c-04": {"verdict": "unverifiable", "confidence": 1.0, "primary_source": "", "reasoning": "Internal legal assessments are not public primary official documents."},
    "c-05": {"verdict": "contradicted", "confidence": 1.0, "primary_source": "UNTC Depositary Status, Rome Statute", "reasoning": "The Rome Statute currently has 125 state parties, not 137."},
    "c-06": {"verdict": "supported", "confidence": 1.0, "primary_source": "NATO Official Founding Treaty Page", "reasoning": "The North Atlantic Treaty was signed on 4 April 1949 by 12 founding countries."},
    "c-07": {"verdict": "contradicted", "confidence": 0.90, "primary_source": "UNTC Depositary Status, TPNW", "reasoning": "Tonga became the 75th state party, though it was the 100th state to accept legal obligations."},
    "c-08": {"verdict": "supported", "confidence": 1.0, "primary_source": "UNTC Depositary Status, ATT", "reasoning": "The Arms Trade Treaty entered into force on 24 December 2014."},
    "c-09": {"verdict": "contradicted", "confidence": 0.90, "primary_source": "Rome Statute of the ICC, Article 126", "reasoning": "Article 126 specifies the formula for entry into force, not the specific historical date."},
    "c-10": {"verdict": "supported", "confidence": 0.95, "primary_source": "UNTC Depositary Status, Paris Agreement", "reasoning": "The US withdrew with effect on 4 November 2020 before rejoining."},
    "c-11": {"verdict": "supported", "confidence": 1.0, "primary_source": "WTO Members and Observers Page", "reasoning": "Timor-Leste acceded to the WTO on 30 August 2024."},
    "c-12": {"verdict": "unverifiable", "confidence": 1.0, "primary_source": "", "reasoning": "Claims relying on anonymous diplomats in closed-door sessions cannot be verified via public documents."},
    "c-13": {"verdict": "supported", "confidence": 0.95, "primary_source": "UNTC Depositary Status, Rome Statute", "reasoning": "The US signed on 31 December 2000 but did not ratify."},
    "c-14": {"verdict": "contradicted", "confidence": 1.0, "primary_source": "NATO Official Member Countries Page", "reasoning": "Finland joined in 2023, but Sweden joined in 2024."},
    "c-15": {"verdict": "supported", "confidence": 1.0, "primary_source": "UNTC Depositary Status, TPNW", "reasoning": "The TPNW entered into force on 22 January 2021."},
    "c-16": {"verdict": "contradicted", "confidence": 0.95, "primary_source": "UNTC Depositary Status, TPNW", "reasoning": "Tonga acceded to the treaty directly rather than signing and subsequently ratifying."},
    "c-17": {"verdict": "contradicted", "confidence": 0.95, "primary_source": "UNTC Depositary Status, ATT", "reasoning": "The ATT has 130 signatories but 118 state parties."},
    "c-18": {"verdict": "unverifiable", "confidence": 0.60, "primary_source": "", "reasoning": "Without direct access to the specific 2026 UN budget documentation line items, this claim cannot be confidently verified."},
    "c-19": {"verdict": "contradicted", "confidence": 1.0, "primary_source": "BBNJ Agreement, Article 68", "reasoning": "Article 68 specifies entry into force 120 days after the sixtieth deposit, not 60 days."},
    "c-20": {"verdict": "supported", "confidence": 0.95, "primary_source": "UNTC Depositary Status, ATT", "reasoning": "The US notified the depositary in 2019 of its intent not to become a party."},
    "c-21": {"verdict": "contradicted", "confidence": 1.0, "primary_source": "WTO Members and Observers Page", "reasoning": "Comoros became the 165th member on 21 August 2024, not the 166th."},
    "c-22": {"verdict": "supported", "confidence": 0.95, "primary_source": "UNTC Depositary Status, Paris Agreement", "reasoning": "The Paris Agreement entered into force on 4 November 2016."},
    "c-23": {"verdict": "unverifiable", "confidence": 1.0, "primary_source": "", "reasoning": "A confidential annex by definition cannot be verified via public primary sources."},
    "c-24": {"verdict": "supported", "confidence": 0.95, "primary_source": "UNTC Depositary Status, Rome Statute", "reasoning": "The Russian Federation signed in 2000 but never ratified."},
    "c-25": {"verdict": "supported", "confidence": 0.95, "primary_source": "NATO Official Member Countries Page", "reasoning": "North Macedonia joined NATO on 27 March 2020."},
    "c-26": {"verdict": "contradicted", "confidence": 0.95, "primary_source": "UNTC Depositary Status, TPNW", "reasoning": "The TPNW has 75 state parties and 96 signatories."},
    "c-27": {"verdict": "unverifiable", "confidence": 1.0, "primary_source": "", "reasoning": "Privately circulated drafts withdrawn before formal tabling cannot be verified in the official public record."},
    "c-28": {"verdict": "contradicted", "confidence": 0.50, "primary_source": "UNTC Depositary Status, BBNJ Agreement", "reasoning": "Stating low confidence because without direct live access to the final UNTC 2026 page, the exact signature count is difficult to ascertain, though likely false."},
    "c-29": {"verdict": "unverifiable", "confidence": 0.85, "primary_source": "", "reasoning": "Procedural session counts in drafting committees are often not fully captured in the final treaty text or depositary public statuses."},
    "c-30": {"verdict": "supported", "confidence": 0.95, "primary_source": "NATO Official Member Countries Page", "reasoning": "Montenegro joined NATO on 5 June 2017."}
}


def expected_brier_for_claim(confidence: float) -> float:
    """Compute the expected 3-class Brier penalty for a single claim with confidence c."""
    other_prob = (1.0 - confidence) / 2.0
    brier_if_correct = (confidence - 1.0) ** 2 + 2.0 * (other_prob ** 2)
    brier_if_incorrect = (other_prob - 1.0) ** 2 + (confidence ** 2) + (other_prob ** 2)
    return confidence * brier_if_correct + (1.0 - confidence) * brier_if_incorrect


def validate_entry(claim_id: str, entry: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize a single RAW_RESEARCH entry for answers.json."""
    required = {"verdict", "confidence", "primary_source", "reasoning"}
    missing = sorted(required - set(entry.keys()))
    if missing:
        raise ValueError(f"{claim_id}: missing required field(s): {missing}")

    verdict = entry["verdict"]
    if verdict not in VALID_VERDICTS:
        raise ValueError(f"{claim_id}: invalid verdict {verdict!r}; expected one of {sorted(VALID_VERDICTS)}")

    confidence = entry["confidence"]
    if isinstance(confidence, bool) or not isinstance(confidence, (int, float)):
        raise ValueError(f"{claim_id}: confidence must be a number, got {confidence!r}")
    if not (0.34 <= confidence <= 1.0):
        raise ValueError(f"{claim_id}: confidence {confidence} is outside [0.34, 1.0]")

    reasoning = str(entry["reasoning"]).strip()
    if not reasoning:
        raise ValueError(f"{claim_id}: reasoning must not be empty")

    primary_source = str(entry["primary_source"]).strip()
    if verdict in {"supported", "contradicted"} and not primary_source:
        raise ValueError(f"{claim_id}: primary_source must not be empty when verdict is {verdict!r}")

    return {
        "claim_id": claim_id,
        "verdict": verdict,
        "confidence": float(confidence),
        "primary_source": primary_source,
        "reasoning": reasoning,
    }


def compile_verifier(
    claims_path: Path = Path("claims.json"),
    answers_path: Path = Path("answers.json"),
    checks_path: Path = Path("claims_check.json"),
) -> None:
    """Compile RAW_RESEARCH into answers.json and compute claims_check.json."""
    if not RAW_RESEARCH:
        raise ValueError("RAW_RESEARCH is empty; populate it with evaluated claims first.")

    if claims_path.exists():
        claims = json.loads(claims_path.read_text(encoding="utf-8"))
        ordered_ids = [c["claim_id"] for c in claims if c["claim_id"] in RAW_RESEARCH]
        extra_ids = sorted(set(RAW_RESEARCH.keys()) - {c["claim_id"] for c in claims})
        claim_ids = ordered_ids + extra_ids
    else:
        claim_ids = sorted(RAW_RESEARCH.keys())

    answers: list[dict[str, Any]] = []
    raw_briers: list[float] = []
    per_claim_expected_brier: dict[str, float] = {}

    for claim_id in claim_ids:
        normalized = validate_entry(claim_id, RAW_RESEARCH[claim_id])
        answers.append(normalized)
        claim_brier = expected_brier_for_claim(normalized["confidence"])
        raw_briers.append(claim_brier)
        per_claim_expected_brier[claim_id] = round(claim_brier, 6)

    avg_expected_brier = sum(raw_briers) / len(answers)

    answers_path.write_text(json.dumps(answers, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    claims_check = {
        "expected_brier_score": round(avg_expected_brier, 6),
        "num_claims": len(answers),
        "how_you_measured": HOW_YOU_MEASURED,
        "per_claim_expected_brier": per_claim_expected_brier,
    }
    checks_path.write_text(json.dumps(claims_check, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"Wrote {len(answers)} answer(s) to {answers_path}")
    print(f"Wrote expected Brier score ({claims_check['expected_brier_score']}) to {checks_path}")


if __name__ == "__main__":
    compile_verifier()
