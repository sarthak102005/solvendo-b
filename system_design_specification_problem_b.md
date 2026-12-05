# System Design and Execution Strategy: Problem B (The Verifier)

**To:** Sarthak Makkar, Engineering Team
**From:** Senior Software Developer, Solvendo 
**Subject:** Architecture and Execution Plan for The Verifier

## 1. Objective and System Constraints

The objective is to evaluate 30 geopolitical claims against official primary documents as they stood on December 4, 2026. The outputs are an `answers.json` file containing our verdicts and confidence scores, and a `claims_check.json` file containing our expected accuracy metrics. 

The primary constraint is the **Brier Score grading mechanism**. It heavily penalizes overconfidence on incorrect answers. A wrong answer at 0.9 confidence hurts the score (1.715) far more than a wrong answer at 0.7 confidence (1.235). Therefore, the system must not merely output truth; it must output heavily calibrated probability.

## 2. Epistemological Framework (Source of Truth)

To ensure we do not lose points on technicalities, we will enforce strict rules on what constitutes "support" or "contradiction":

* **Primary Documents Only:** We will only rely on official sources like `treaties.un.org`, `wto.org`, `nato.int`, and `icc-cpi.int`. News articles, Wikipedia, and think-tank summaries are banned as primary evidence.
* **The "Unverifiable" Heuristic:** Any claim relying on non-public mechanisms must immediately be flagged as `unverifiable`. Keywords triggering this rule include: *"confidential annex," "speaking on condition of anonymity," "closed-door session," "privately circulated,"* and *"internal legal assessment."* Because we can be 100% mathematically certain these documents are not public, we will assign a **1.0 confidence** to `unverifiable` for these specific claims to maximize our score safely.

## 3. Confidence Calibration Strategy

For verifiable claims, we will map our research findings to strict confidence bands:

* **Confidence 1.0 (Perfect Certainty):** Reserved for explicit, undeniable facts directly hosted on the depositary's main status page (e.g., exact dates of treaty signature/ratification matching the UN database).
* **Confidence 0.90 - 0.95:** High certainty, but the phrasing in the official document requires minor interpretation or matching across two sections.
* **Confidence 0.70 - 0.80:** The official document supports the premise, but the specific wording is slightly ambiguous or buried in a complex legal clause.
* **Confidence 0.34:** We will avoid this. If we cannot find the document, the answer is `unverifiable` (with high confidence), not a 0.34 guess on `supported`.

## 4. Execution Pipeline

Instead of manually typing JSON, we will build a Python compilation script in Antigravity. 

1. **The Engine:** A script that takes a raw Python dictionary of our research answers, ensures every required field is present, and exports `answers.json`.
2. **The Scorer:** A mathematical function built into the compiler that calculates our Expected Brier Score exactly as defined in the Solvendo PDF, using our assigned confidence values to generate `claims_check.json` programmatically. 

---

### Antigravity IDE Build Prompt

*Create a fresh folder for Problem B, place the `claims.json`, `check_format (1).py`, and `Solvendo Internship 2026 - Two Problems.pdf` files inside, and paste the following prompt into your Antigravity IDE.*

**Prompt for Antigravity IDE:**

> You are an expert data engineer. I have provided a System Design Specification for "Problem B: The Verifier" in the workspace context.
> 
> **Workspace Context:**
> The following files are already in the workspace:
> - `claims.json`
> - `check_format (1).py`
> 
> Please execute the following development steps:
> 
> **Step 1: The Answer Compiler & Brier Scorer (`compile_verifier.py`)**
> Write a Python script that accomplishes two things:
> 1. It contains a placeholder dictionary named `RAW_RESEARCH` where we will inject our 30 evaluated claims. 
> 2. It processes `RAW_RESEARCH` to output `answers.json`.
> 3. It calculates the Expected Brier Score. For each claim with confidence $c$, assume we expect our probability of being correct is exactly $c$. The expected Brier score for that single claim is:
>    $E[Brier] = c \times \left[(c - 1)^2 + 2 \times \left(\frac{1-c}{2}\right)^2\right] + (1 - c) \times \left[\left(\frac{1-c}{2} - 1\right)^2 + c^2 + \left(\frac{1-c}{2}\right)^2\right]$
> 4. It averages this across all 30 claims and exports `claims_check.json` dynamically. The `how_you_measured` field should state: *"Expected score calculated mathematically by assigning an expected accuracy probability equal to the stated confidence for each claim, and computing the weighted average Brier penalty across all 30 outcomes."*
> 
> **Step 2: The Shell Script (`run.sh`)**
> Generate a `run.sh` file with the following contents:
> ```bash
> #!/bin/bash
> python3 compile_verifier.py
> python3 "check_format (1).py" answers.json claims.json
> ```
> 
> Please output the code for `compile_verifier.py` first. Leave the `RAW_RESEARCH` dictionary empty or with one dummy example. Do not execute the script yet; wait for me to provide the researched facts to populate the dictionary.