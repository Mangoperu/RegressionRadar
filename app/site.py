"""The website: live alerts, a replay and the scores. Start: streamlit run app/site.py

It reads only small files from the repository, so it needs no database and no keys.
"""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent.parent
LINK = "https://github.com/microsoft/vscode/issues/"


def read(path, empty):
    file = ROOT / path
    return json.loads(file.read_text(encoding="utf-8")) if file.exists() else empty


st.set_page_config(page_title="RegressionRadar", page_icon="📡")
st.title("RegressionRadar")
st.write("Spots a broken VS Code update early by reading new public bug reports and grouping the ones about the same problem.")
st.caption("Student project, not connected to Microsoft. It only reads public reports and never posts.")

live, replay, scores = st.tabs(["Live alerts", "Replay a real day", "How good is it?"])

with live:
    status = read("alerts/status.json", None)
    if status:
        st.write(f"Last run: **{status['last_run'][:16].replace('T', ' ')} UTC**, {status['reports_read']} reports from the last 16 days.")
    else:
        st.info("The live run hasn't started yet.")
    for alert in reversed(read("alerts/alerts.json", [])):
        with st.expander(f"{alert['saved_at'][:10]}: {alert['problem']} ({len(alert['reports'])} reports)"):
            st.markdown((ROOT / "alerts" / alert["file"]).read_text(encoding="utf-8"))

with replay:
    cases = read("evals/replay.json", [])
    if not cases:
        st.info("No replay saved yet.")
    else:
        names = [case["name"] for case in cases]
        case = cases[names.index(st.selectbox("Problem", names))]
        st.write("The system read the reports in the order they arrived, without seeing any later ones.")
        left, middle, right = st.columns(3)
        left.metric("First report in the alarm", case["first"])
        middle.metric("Alarm raised", case["raised"])
        right.metric("Reports needed", case["size"])
        counts = pd.DataFrame(case["hourly"], columns=["Hour (UTC)", "Reports"])
        counts["Hour (UTC)"] = pd.to_datetime(counts["Hour (UTC)"])
        st.bar_chart(counts, x="Hour (UTC)", y="Reports")
        st.markdown(case["incident"])

with scores:
    results = ROOT / "evals/results.md"
    st.markdown(results.read_text(encoding="utf-8") if results.exists() else "Not measured yet.")
