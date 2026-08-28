import os
import json
import csv
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

from rule_checker import check_case


# ============================================================
# CONFIGURATION
# ============================================================

# Load variables from .env
load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")

if not API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. "
        "Make sure your .env file contains GROQ_API_KEY."
    )

# Initialize Groq client
client = Groq(api_key=API_KEY)

# Dataset
DATA_FILE = Path("data/cases.csv")

# AI model
MODEL_NAME = "openai/gpt-oss-20b"


# ============================================================
# LOAD CASES
# ============================================================

def load_cases():
    """
    Load troubleshooting cases from cases.csv.
    """

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    with open(
        DATA_FILE,
        newline="",
        encoding="utf-8-sig"
    ) as file:

        cases = list(csv.DictReader(file))

    return cases


# ============================================================
# BUILD AI PROMPT
# ============================================================

def build_prompt(case, rule_findings):
    """
    Build the evidence-grounded prompt for NetSage AI.
    """

    prompt = f"""
You are NetSage AI, an AI-assisted Cisco network
troubleshooting assistant.

Your purpose is to help a network engineer identify
the most likely cause of a network problem.

IMPORTANT SAFETY RULE:

Human review is mandatory.

You must NEVER automatically apply a Cisco configuration
change.

You may only recommend troubleshooting or fix steps.

============================================================
CASE INFORMATION
============================================================

Case ID:
{case['case_id']}

Issue Type:
{case['concept_tag']}

Severity:
{case['severity']}

SYMPTOM:
{case['symptom']}

TOPOLOGY:
{case['topology_note']}

SHOW-COMMAND EVIDENCE:
{case['show_outputs']}

============================================================
DETERMINISTIC RULE CHECKER FINDINGS
============================================================

{rule_findings}

============================================================
TASK
============================================================

Analyze the supplied evidence.

Determine:

1. The most likely root cause.
2. Your confidence level.
3. The evidence supporting the diagnosis.
4. The relevant OSI layer.
5. The next Cisco diagnostic command that should be run.
6. Recommended fix steps.

============================================================
IMPORTANT RULES
============================================================

1. Use ONLY the supplied evidence.

2. Do NOT invent command output.

3. Reference the actual show-command evidence
   when explaining the diagnosis.

4. The deterministic rule-checker findings are
   supporting evidence, not absolute truth.

5. If the evidence is insufficient, use lower
   confidence and request another diagnostic command.

6. Never claim that a configuration change
   has already been applied.

7. Never automatically modify network configuration.

8. Human review is ALWAYS required.

============================================================
REQUIRED JSON FORMAT
============================================================

Return ONLY valid JSON.

{{
    "root_cause": "Most likely root cause",

    "confidence": "low|medium|high",

    "evidence": [
        "Specific evidence from the supplied data"
    ],

    "osi_layer": "Relevant OSI layer",

    "next_command": "Next Cisco diagnostic command",

    "fix_steps": [
        "Recommended troubleshooting or fix step",
        "Another recommended step"
    ],

    "human_review_required": true
}}
"""

    return prompt


# ============================================================
# AI DIAGNOSIS
# ============================================================

def diagnose(case):
    """
    Run deterministic checks and then ask the AI
    to diagnose the case.
    """

    # Run rule checker first
    rule_findings = check_case(case)

    # Build evidence-grounded prompt
    prompt = build_prompt(
        case,
        rule_findings
    )

    # Call Groq
    response = client.chat.completions.create(
        model=MODEL_NAME,

        messages=[
            {
                "role": "system",
                "content": (
                    "You are NetSage AI, an evidence-grounded "
                    "Cisco network troubleshooting assistant. "
                    "Human review is mandatory."
                )
            },
            {
                "role": "user",
                "content": prompt
            }
        ],

        temperature=0.1,

        response_format={
            "type": "json_object"
        }
    )

    # Extract AI response
    content = response.choices[0].message.content

    # Convert JSON string to Python dictionary
    diagnosis = json.loads(content)

    return diagnosis, rule_findings


# ============================================================
# DISPLAY DIAGNOSIS
# ============================================================

def display_diagnosis(case, diagnosis, rule_findings):
    """
    Display the diagnosis in a readable format.
    """

    print()
    print("=" * 70)
    print("NETSAGE AI - DIAGNOSIS")
    print("=" * 70)

    print()
    print(f"Case ID       : {case['case_id']}")
    print(f"Issue Type    : {case['concept_tag']}")
    print(f"Severity      : {case['severity']}")

    print()
    print("SYMPTOM")
    print("-" * 70)
    print(case["symptom"])

    print()
    print("RULE CHECKER FINDINGS")
    print("-" * 70)

    if rule_findings:

        for finding in rule_findings:
            print(f"[RULE] {finding}")

    else:

        print(
            "[INFO] No deterministic rule triggered."
        )

    print()
    print("AI DIAGNOSIS")
    print("-" * 70)

    print(
        json.dumps(
            diagnosis,
            indent=4
        )
    )

    print()
    print("=" * 70)


# ============================================================
# MAIN
# ============================================================

def main():

    print("=" * 70)
    print("NetSage AI - AI Diagnosis Engine")
    print("=" * 70)

    # Load cases
    cases = load_cases()

    print(
        f"Cases available: {len(cases)}"
    )

    print()

    # --------------------------------------------------------
    # For now, test Case C001
    # --------------------------------------------------------

    case = next(
        (
            case
            for case in cases
            if case["case_id"] == "C001"
        ),
        None
    )

    if case is None:

        raise ValueError(
            "Case C001 was not found in cases.csv."
        )

    print(
        f"Testing Case: {case['case_id']}"
    )

    print(
        f"Issue: {case['concept_tag']}"
    )

    print()

    print(
        "Running deterministic checks..."
    )

    # Run diagnosis
    print()

    print(
        "Sending evidence to AI..."
    )

    try:

        diagnosis, rule_findings = diagnose(case)

    except Exception as error:

        print()
        print("=" * 70)
        print("AI DIAGNOSIS ERROR")
        print("=" * 70)

        print(
            f"{type(error).__name__}: {error}"
        )

        print()
        print(
            "Check your API key, model name, "
            "internet connection, and Groq account access."
        )

        return

    # Display result
    display_diagnosis(
        case,
        diagnosis,
        rule_findings
    )


# ============================================================
# PROGRAM ENTRY POINT
# ============================================================

if __name__ == "__main__":
    main()