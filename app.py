import csv
from pathlib import Path

import pandas as pd
import streamlit as st

from diagnoser import diagnose


# ============================================================
# CONFIGURATION
# ============================================================

DATA_FILE = Path("data/cases.csv")
REVIEW_FILE = Path("logs/review_log.csv")

TOPOLOGY_GALLERY_URL = (
    "https://lalitha-soc.blogspot.com/"
    "2026/08/netsage-ai-topology-gallery.html"
)


st.set_page_config(
    page_title="NetSage AI",
    page_icon="🛠️",
    layout="wide"
)


# ============================================================
# FILE SETUP
# ============================================================

def initialize_review_file():
    """Create review_log.csv if it does not exist."""

    REVIEW_FILE.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if not REVIEW_FILE.exists():

        with open(
            REVIEW_FILE,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "case_id",
                "decision",
                "reviewer_note",
                "ai_root_cause",
                "human_corrected_diagnosis"
            ])


def load_cases():
    """Load troubleshooting cases."""

    if not DATA_FILE.exists():

        st.error(
            f"Dataset not found: {DATA_FILE}"
        )

        st.stop()

    return pd.read_csv(DATA_FILE)


def load_reviews():
    """Load human review records."""

    initialize_review_file()

    return pd.read_csv(REVIEW_FILE)


# ============================================================
# SAVE HUMAN REVIEW
# ============================================================

def save_review(
    case_id,
    decision,
    reviewer_note,
    ai_root_cause,
    human_corrected_diagnosis
):
    """Save human review decision."""

    initialize_review_file()

    with open(
        REVIEW_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            case_id,
            decision,
            reviewer_note,
            ai_root_cause,
            human_corrected_diagnosis
        ])


# ============================================================
# APPLICATION HEADER
# ============================================================

st.title("NetSage AI")

st.subheader(
    "AI-Assisted Cisco Network Troubleshooting"
)

st.write(
    "Analyze network symptoms and command evidence, "
    "identify likely faults, and require human review "
    "before accepting a proposed fix."
)

st.divider()


# ============================================================
# LOAD DATA
# ============================================================

cases = load_cases()
reviews = load_reviews()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("NetSage AI")

st.sidebar.metric(
    "Total Cases",
    len(cases)
)

st.sidebar.metric(
    "Human Reviews",
    len(reviews)
)

st.sidebar.info(
    "Human approval is mandatory. "
    "NetSage AI never automatically changes "
    "network configuration."
)


# ============================================================
# TABS
# ============================================================

tab_diagnose, tab_dashboard, tab_responsible = st.tabs([
    "Diagnosis",
    "Dashboard",
    "Responsible AI"
])


# ============================================================
# DIAGNOSIS TAB
# ============================================================

with tab_diagnose:

    st.header("Network Troubleshooting")

    case_id = st.selectbox(
        "Select Case",
        cases["case_id"].tolist()
    )

    case = cases[
        cases["case_id"] == case_id
    ].iloc[0]

    # --------------------------------------------------------
    # Case information
    # --------------------------------------------------------

    col1, col2 = st.columns(2)

    with col1:

        st.subheader("Problem")

        st.write(
            f"**Issue Type:** {case['concept_tag']}"
        )

        st.write(
            f"**Severity:** {case['severity']}"
        )

        st.write(
            f"**OSI Layer:** {case['osi_layer']}"
        )

        st.write(
            f"**Symptom:** {case['symptom']}"
        )

    with col2:

        st.subheader("Topology")

        st.write(
            case["topology_note"]
        )

    # --------------------------------------------------------
    # Show-command Evidence
    # --------------------------------------------------------

    st.subheader("Show-Command Evidence")

    st.code(
        case["show_outputs"],
        language="text"
    )

    # --------------------------------------------------------
    # Run Diagnosis
    # --------------------------------------------------------

    if st.button(
        "Run NetSage AI Diagnosis",
        type="primary"
    ):

        with st.spinner(
            "Analyzing network evidence..."
        ):

            try:

                diagnosis, rule_findings = diagnose(
                    case
                )

                st.session_state[
                    "diagnosis"
                ] = diagnosis

                st.session_state[
                    "rule_findings"
                ] = rule_findings

                st.session_state[
                    "diagnosed_case"
                ] = case_id

            except Exception as error:

                st.error(
                    f"Diagnosis failed: {error}"
                )

    # --------------------------------------------------------
    # Display Diagnosis
    # --------------------------------------------------------

    if (
        "diagnosis" in st.session_state
        and st.session_state.get(
            "diagnosed_case"
        ) == case_id
    ):

        diagnosis = st.session_state[
            "diagnosis"
        ]

        rule_findings = st.session_state[
            "rule_findings"
        ]

        st.divider()

        st.header("AI Diagnosis")

        # ----------------------------------------------------
        # Root Cause / Confidence
        # ----------------------------------------------------

        col1, col2 = st.columns(2)

        with col1:

            st.subheader("Root Cause")

            st.write(
                diagnosis.get(
                    "root_cause",
                    "Not provided"
                )
            )

        with col2:

            st.subheader("Confidence")

            st.write(
                diagnosis.get(
                    "confidence",
                    "Not provided"
                )
            )

        # ----------------------------------------------------
        # Evidence
        # ----------------------------------------------------

        st.subheader("Evidence")

        evidence = diagnosis.get(
            "evidence",
            []
        )

        if evidence:

            for item in evidence:

                st.write(
                    f"• {item}"
                )

        else:

            st.write(
                "No evidence provided."
            )

        # ----------------------------------------------------
        # OSI Layer
        # ----------------------------------------------------

        st.subheader("OSI Layer")

        st.write(
            diagnosis.get(
                "osi_layer",
                "Not provided"
            )
        )

        # ----------------------------------------------------
        # Next Diagnostic Command
        # ----------------------------------------------------

        st.subheader(
            "Next Diagnostic Command"
        )

        st.code(
            diagnosis.get(
                "next_command",
                "Not provided"
            )
        )

        # ----------------------------------------------------
        # Recommended Fix
        # ----------------------------------------------------

        st.subheader(
            "Recommended Fix Steps"
        )

        fix_steps = diagnosis.get(
            "fix_steps",
            []
        )

        if fix_steps:

            for index, step in enumerate(
                fix_steps,
                start=1
            ):

                st.write(
                    f"{index}. {step}"
                )

        else:

            st.write(
                "No fix steps provided."
            )

        # ----------------------------------------------------
        # Human Review
        # ----------------------------------------------------

        st.divider()

        st.header(
            "Human Review — Mandatory"
        )

        st.warning(
            "Do not apply a network configuration "
            "change until the diagnosis has been reviewed."
        )

        decision = st.radio(
            "Reviewer Decision",
            [
                "Accepted",
                "Edited",
                "Rejected"
            ],
            horizontal=True
        )

        reviewer_note = st.text_area(
            "Reviewer Note",
            placeholder=(
                "Explain why the diagnosis was "
                "accepted, edited, or rejected."
            )
        )

        corrected = st.text_area(
            "Human-Corrected Diagnosis "
            "(required for Edited/Rejected)",
            placeholder=(
                "Enter the corrected diagnosis "
                "if the AI was incorrect."
            )
        )

        if st.button(
            "Save Human Review"
        ):

            if (
                decision in [
                    "Edited",
                    "Rejected"
                ]
                and not corrected.strip()
            ):

                st.error(
                    "Please provide the human-corrected "
                    "diagnosis."
                )

            else:

                save_review(
                    case_id,
                    decision,
                    reviewer_note,
                    diagnosis.get(
                        "root_cause",
                        ""
                    ),
                    corrected
                )

                st.success(
                    "Human review saved successfully."
                )

                st.info(
                    "No network configuration was "
                    "automatically changed."
                )


# ============================================================
# DASHBOARD
# ============================================================

with tab_dashboard:

    st.header(
        "NetSage AI Dashboard"
    )

    reviews = load_reviews()

    total_cases = len(cases)
    total_reviews = len(reviews)

    accepted = len(
        reviews[
            reviews["decision"] == "Accepted"
        ]
    )

    edited = len(
        reviews[
            reviews["decision"] == "Edited"
        ]
    )

    rejected = len(
        reviews[
            reviews["decision"] == "Rejected"
        ]
    )

    # --------------------------------------------------------
    # Metrics
    # --------------------------------------------------------

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Cases",
        total_cases
    )

    col2.metric(
        "Reviews",
        total_reviews
    )

    col3.metric(
        "Accepted",
        accepted
    )

    col4.metric(
        "Edited / Rejected",
        edited + rejected
    )

    # --------------------------------------------------------
    # AI Agreement
    # --------------------------------------------------------

    if total_reviews > 0:

        agreement = (
            accepted / total_reviews
        ) * 100

    else:

        agreement = 0

    st.metric(
        "AI / Human Agreement",
        f"{agreement:.1f}%"
    )

    # --------------------------------------------------------
    # Issue Distribution
    # --------------------------------------------------------

    st.subheader(
        "Troubleshooting Issue Types"
    )

    issue_counts = cases[
        "concept_tag"
    ].value_counts()

    st.bar_chart(
        issue_counts
    )

    # --------------------------------------------------------
    # Severity Distribution
    # --------------------------------------------------------

    st.subheader(
        "Severity Distribution"
    )

    severity_counts = cases[
        "severity"
    ].value_counts()

    st.bar_chart(
        severity_counts
    )

    # ========================================================
    # TOPOLOGY GALLERY
    # ========================================================

    st.divider()

    st.subheader(
        "Network Topology Gallery"
    )

    st.write(
        "View the Cisco Packet Tracer topology "
        "diagrams for all 30 troubleshooting cases."
    )

    st.link_button(
        "View All 30 Topologies",
        TOPOLOGY_GALLERY_URL
    )

    # --------------------------------------------------------
    # Human Review Records
    # --------------------------------------------------------

    st.divider()

    st.subheader(
        "Human Review Records"
    )

    if total_reviews > 0:

        st.dataframe(
            reviews,
            width="stretch"
        )

    else:

        st.info(
            "No human reviews recorded yet."
        )


# ============================================================
# RESPONSIBLE AI
# ============================================================

with tab_responsible:

    st.header(
        "Responsible AI Log"
    )

    st.write(
        "This section records cases where a human "
        "reviewer corrected or rejected an AI diagnosis."
    )

    reviews = load_reviews()

    corrected_reviews = reviews[
        reviews["decision"].isin(
            ["Edited", "Rejected"]
        )
    ]

    st.metric(
        "Corrected AI Responses",
        len(corrected_reviews)
    )

    if len(corrected_reviews) > 0:

        st.dataframe(
            corrected_reviews,
            width="stretch"
        )

    else:

        st.info(
            "No corrected AI responses recorded yet."
        )

    st.warning(
        "The AI is advisory only. Human review "
        "is required before accepting a proposed fix."
    )
