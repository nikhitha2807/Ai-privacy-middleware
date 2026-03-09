from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd
import plotly.express as px
import streamlit as st

from cybersecurity_agent.crew import create_pii_crew
from cybersecurity_agent.privacy_shield import PrivacyShield


AUDIT_LOG_PATH = Path("privacy_audit_log.jsonl")
AI_PROXY_LOG_PATH = Path("ai_proxy_requests.jsonl")


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    data: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                data.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return data


def build_entity_dataframe(audit_entries: List[Dict[str, Any]]) -> pd.DataFrame:
    rows: List[Dict[str, Any]] = []
    for entry in audit_entries:
        ts = entry.get("timestamp")
        mode = entry.get("mode")
        incident = (entry.get("incident") or {}).get("incident_level", "none")
        entities = entry.get("entities", [])
        for e in entities:
            rows.append(
                {
                    "timestamp": ts,
                    "date": ts[:10] if isinstance(ts, str) else None,
                    "mode": mode,
                    "incident_level": incident,
                    "type": e.get("type"),
                }
            )
    if not rows:
        return pd.DataFrame(
            columns=["timestamp", "date", "mode", "incident_level", "type"]
        )
    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df


def main() -> None:
    st.set_page_config(page_title="PrivacyShield Dashboard", layout="wide")
    st.title("🔐 PrivacyShield & PII Middleware Dashboard")

    st.sidebar.header("Controls")
    mode_filter = st.sidebar.multiselect(
        "Filter by mode",
        options=["strict", "mask", "synthetic"],
        default=["strict", "mask", "synthetic"],
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("Test sanitize")
    test_text = st.sidebar.text_area(
        "Sample text",
        "Email john@example.com, card 4242 4242 4242 4242, api_key-SECRET123",
        height=120,
    )
    test_mode = st.sidebar.selectbox(
        "Mode", options=["strict", "mask", "synthetic"], index=1
    )
    if st.sidebar.button("Run sanitize"):
        shield = PrivacyShield(mode=test_mode)
        redacted, log_entry = shield.sanitize(test_text)
        st.sidebar.markdown("**Redacted output**")
        st.sidebar.code(redacted)
        st.sidebar.markdown("**Log entry**")
        st.sidebar.json(log_entry)

    st.sidebar.markdown("---")
    st.sidebar.subheader("Run crew simulation")
    if st.sidebar.button("Run PII test crew"):
        prompts = [
            "Contact john@example.com api_key=sk-123",
            "Customer phone 555-123-4567 and acct_ABC999",
            "Financial record: card 4242 4242 4242 4242 for alice@example.org",
            "Vault token api_key-ULTRA-SECRET for payroll",
            "Long context: user lives at 123 Main St, email bob@example.com, "
            "account acct_123456789, please ensure everything is redacted.",
        ]
        with st.spinner("Running crew simulation..."):
            crew = create_pii_crew()
            result = crew.kickoff(
                inputs={"prompts": prompts, "current_year": str(datetime.now().year)}
            )
        st.success("Crew simulation completed.")
        st.markdown("**CiscoAgent / crew result**")
        st.write(result)

    # ------------------------------------------------------------------
    # Load logs
    # ------------------------------------------------------------------
    audit_entries = load_jsonl(AUDIT_LOG_PATH)
    ai_proxy_entries = load_jsonl(AI_PROXY_LOG_PATH)

    if not audit_entries:
        st.warning(
            f"No PrivacyShield audit log found at `{AUDIT_LOG_PATH}` yet. "
            "Run the API proxy or crew to generate data."
        )

    df_entities = build_entity_dataframe(audit_entries)
    if mode_filter:
        df_entities = df_entities[df_entities["mode"].isin(mode_filter)]

    col1, col2, col3 = st.columns(3)
    total_redactions = len(df_entities)
    high_incidents = (df_entities["incident_level"] == "high").sum()
    unique_types = df_entities["type"].nunique() if not df_entities.empty else 0

    col1.metric("Total redactions", total_redactions)
    col2.metric("High severity incidents", int(high_incidents))
    col3.metric("Entity types detected", int(unique_types))

    st.markdown("### Entity distribution")
    if not df_entities.empty:
        entity_counts = df_entities["type"].value_counts().reset_index()
        entity_counts.columns = ["type", "count"]
        fig_pie = px.pie(
            entity_counts,
            names="type",
            values="count",
            title="Redactions by entity type",
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("No entity data available yet.")

    st.markdown("### Daily redaction & incident stats")
    if not df_entities.empty:
        daily = (
            df_entities.groupby(["date", "incident_level"])
            .size()
            .reset_index(name="count")
        )
        fig_line = px.line(
            daily,
            x="date",
            y="count",
            color="incident_level",
            markers=True,
            title="Daily redactions by incident level",
        )
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("No daily stats available yet.")

    st.markdown("### Sample redactions (before / after)")
    samples_rows: List[Dict[str, Any]] = []
    for entry in audit_entries[-50:]:
        samples_rows.append(
            {
                "timestamp": entry.get("timestamp"),
                "mode": entry.get("mode"),
                "incident_level": (entry.get("incident") or {}).get(
                    "incident_level", "none"
                ),
                "original": entry.get("original"),
                "redacted": entry.get("redacted"),
            }
        )
    if samples_rows:
        df_samples = pd.DataFrame(samples_rows)
        st.dataframe(
            df_samples.sort_values("timestamp", ascending=False),
            use_container_width=True,
        )
    else:
        st.info("No sample redactions to display yet.")

    st.markdown("### AI proxy requests (latest)")
    if ai_proxy_entries:
        df_ai = pd.DataFrame(ai_proxy_entries[-50:])
        st.dataframe(df_ai, use_container_width=True)
    else:
        st.info("No AI proxy audit entries yet.")


if __name__ == "__main__":
    main()

