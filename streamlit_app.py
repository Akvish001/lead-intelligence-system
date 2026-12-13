import json
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

APP_DIR = Path(__file__).resolve().parent
MAIN_PY = APP_DIR / "main.py"
REQUIRED = ["name", "company", "company_size", "industry", "source", "last_interaction_date"]

st.set_page_config(
    page_title="Lead Intelligence | Sales Operations",
    page_icon="L",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {font-family: Inter, sans-serif;}
.stApp {background:#f4f6fa;color:#17243a;}
.block-container {padding-top:2rem;padding-bottom:3rem;max-width:1500px;}
[data-testid="stSidebar"] {background:#101d33;}
[data-testid="stSidebar"] * {color:#edf3ff !important;}
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding:10px 12px;border-radius:8px;
}
.hero {
    background:linear-gradient(115deg,#12233f,#234c78);
    padding:30px 34px;border-radius:16px;color:white;margin-bottom:25px;
}
.hero h1 {font-size:30px;font-weight:800;margin:0 0 8px 0;color:white;}
.hero p {font-size:14px;color:#d6e4f5;margin:0;}
.eyebrow {font-size:11px;letter-spacing:1.5px;font-weight:700;color:#a9c8ed;text-transform:uppercase;}
.metric {
    background:white;border:1px solid #e4e9f1;border-radius:13px;
    padding:18px 20px;min-height:115px;
}
.metric-label {font-size:12px;color:#65748b;font-weight:600;}
.metric-value {font-size:29px;font-weight:800;color:#172b49;margin-top:8px;}
.metric-note {font-size:11px;color:#8290a4;margin-top:3px;}
.section-title {font-size:19px;font-weight:750;color:#172b49;margin:12px 0;}
.panel {
    background:white;border:1px solid #e4e9f1;border-radius:13px;
    padding:20px;margin-bottom:15px;
}
.small-muted {color:#718096;font-size:12px;}
div.stButton > button {
    border-radius:8px;font-weight:650;min-height:42px;
}
.stDownloadButton button {border-radius:8px;font-weight:650;}
div[data-testid="stFileUploader"] {
    background:white;border:1px dashed #aab9cb;border-radius:12px;padding:14px;
}
hr {border-color:#e4e9f1;}
</style>
""", unsafe_allow_html=True)


def metric_card(label, value, note):
    st.markdown(
        f'<div class="metric"><div class="metric-label">{label}</div>'
        f'<div class="metric-value">{value}</div>'
        f'<div class="metric-note">{note}</div></div>',
        unsafe_allow_html=True,
    )


def normalize_columns(df):
    df = df.copy()
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    return df


def read_report(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


if "manual_leads" not in st.session_state:
    st.session_state.manual_leads = []
if "report" not in st.session_state:
    st.session_state.report = None
if "source_df" not in st.session_state:
    st.session_state.source_df = None
if "run_log" not in st.session_state:
    st.session_state.run_log = ""

with st.sidebar:
    st.markdown("## LEAD INTELLIGENCE")
    st.caption("SALES OPERATIONS PLATFORM")
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Add Leads", "Run Analysis", "Results"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("**AI ENGINE**")
    st.caption("Groq LLM")
    st.caption("Explainable lead scoring")
    st.caption("Automated outreach")
    st.divider()
    st.caption("Internal business workspace")

st.markdown("""
<div class="hero">
  <div class="eyebrow">SALES INTELLIGENCE WORKSPACE</div>
  <h1>Lead Intelligence System</h1>
  <p>Qualify prospects, identify high-value opportunities and prioritize your sales pipeline.</p>
</div>
""", unsafe_allow_html=True)

report = st.session_state.report
stats = report.get("aggregated_stats", {}) if report else {}
records = report.get("all_leads", []) if report else []
total = stats.get("total_processed", len(records))
qualified = stats.get("qualified_count", 0)
rejected = stats.get("rejected_count", 0)
review = stats.get("review_count", 0)

if page == "Overview":
    st.markdown('<div class="section-title">Business overview</div>', unsafe_allow_html=True)
    st.caption("Monitor lead qualification performance and access your workspace.")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("TOTAL PROCESSED", f"{total:,}", "Leads analyzed")
    with c2:
        metric_card("QUALIFIED", f"{qualified:,}", "Potential opportunities")
    with c3:
        metric_card("REJECTED", f"{rejected:,}", "Outside qualification criteria")
    with c4:
        metric_card("NEEDS REVIEW", f"{review:,}", "Requires human attention")

    st.markdown("")
    left, right = st.columns([1.3, 1])

    with left:
        st.markdown('<div class="section-title">Qualification distribution</div>', unsafe_allow_html=True)
        if total:
            chart = pd.DataFrame(
                {"Leads": [qualified, rejected, review]},
                index=["Qualified", "Rejected", "Review"],
            )
            st.bar_chart(chart, height=280)
        else:
            st.info("No analysis results yet. Add leads and run your first analysis.")

    with right:
        st.markdown('<div class="section-title">Workspace activity</div>', unsafe_allow_html=True)
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**1. Add prospects**")
        st.caption("Import a CSV file or enter lead details manually.")
        st.markdown("**2. Run qualification**")
        st.caption("Use Groq AI or deterministic demo mode.")
        st.markdown("**3. Review decisions**")
        st.caption("Inspect scores, reasoning and outreach suggestions.")
        st.markdown('</div>', unsafe_allow_html=True)

    if report:
        st.success("A completed analysis is available in Results.")
    else:
        st.info("Your workspace is ready. Start by adding leads.")

elif page == "Add Leads":
    st.markdown('<div class="section-title">Lead management</div>', unsafe_allow_html=True)
    st.caption("Import prospect data or add individual records.")

    csv_tab, manual_tab = st.tabs(["Upload CSV", "Add manually"])

    with csv_tab:
        uploaded = st.file_uploader("Choose a prospect CSV file", type=["csv"])
        if uploaded:
            try:
                df = normalize_columns(pd.read_csv(uploaded))
                missing = [col for col in REQUIRED if col not in df.columns]
                if missing:
                    st.error("Missing required columns: " + ", ".join(missing))
                    st.caption("Required: " + ", ".join(REQUIRED))
                else:
                    st.session_state.source_df = df[REQUIRED].fillna("")
                    st.success(f"{len(df)} leads loaded successfully.")
                    st.dataframe(df.head(20), use_container_width=True, hide_index=True)
                    st.caption("Preview limited to the first 20 rows.")
            except Exception as exc:
                st.error(f"Unable to read this CSV: {exc}")

        if st.session_state.source_df is not None:
            st.info(f"Ready for analysis: {len(st.session_state.source_df)} imported leads.")

    with manual_tab:
        with st.form("manual_lead_form", clear_on_submit=True):
            a, b = st.columns(2)
            with a:
                name = st.text_input("Contact name")
                company = st.text_input("Company")
                company_size = st.selectbox(
                    "Company size",
                    ["Startup", "Small", "Medium", "Large", "Enterprise", "Unknown"],
                )
            with b:
                industry = st.text_input("Industry")
                source = st.selectbox(
                    "Lead source",
                    ["Website", "LinkedIn", "Referral", "Campaign", "Email", "Other"],
                )
                last_date = st.text_input("Last interaction date", placeholder="YYYY-MM-DD")

            submitted = st.form_submit_button("Add lead", type="primary", use_container_width=True)
            if submitted:
                if not name.strip() or not company.strip():
                    st.error("Contact name and company are required.")
                else:
                    st.session_state.manual_leads.append({
                        "name": name.strip(),
                        "company": company.strip(),
                        "company_size": company_size,
                        "industry": industry.strip(),
                        "source": source,
                        "last_interaction_date": last_date.strip(),
                    })
                    st.success("Lead added to your workspace.")

        if st.session_state.manual_leads:
            st.markdown("**Manually added leads**")
            manual_df = pd.DataFrame(st.session_state.manual_leads)
            st.dataframe(manual_df, use_container_width=True, hide_index=True)
            if st.button("Clear manually added leads"):
                st.session_state.manual_leads = []
                st.rerun()

    st.divider()
    imported_count = len(st.session_state.source_df) if st.session_state.source_df is not None else 0
    manual_count = len(st.session_state.manual_leads)
    metric_card("LEADS READY", f"{imported_count + manual_count:,}", "Imported and manually added records")

elif page == "Run Analysis":
    st.markdown('<div class="section-title">Qualification engine</div>', unsafe_allow_html=True)
    st.caption("Configure the analysis and process your prospect list.")

    imported = st.session_state.source_df
    manual = pd.DataFrame(st.session_state.manual_leads)
    frames = []
    if imported is not None and not imported.empty:
        frames.append(imported)
    if not manual.empty:
        frames.append(manual[REQUIRED])

    combined = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame(columns=REQUIRED)

    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Input summary**")
        st.metric("Available leads", len(combined))
        st.caption("Records ready for qualification")
        st.markdown('</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown("**Analysis configuration**")
        mode = st.radio("Processing mode", ["Groq AI", "Demo rules"], horizontal=True)
        st.caption("Groq AI uses your configured API key. Demo rules run without an API.")
        st.markdown('</div>', unsafe_allow_html=True)

    if st.button("Run lead qualification", type="primary", use_container_width=True, disabled=combined.empty):
        if not MAIN_PY.exists():
            st.error("main.py was not found in the application directory.")
        else:
            with st.spinner("Processing leads. Please wait..."):
                try:
                    with tempfile.TemporaryDirectory() as temp_dir:
                        input_path = Path(temp_dir) / "input_leads.csv"
                        output_path = Path(temp_dir) / "analysis_report.json"
                        combined[REQUIRED].to_csv(input_path, index=False)

                        command = [
                            sys.executable, str(MAIN_PY),
                            "--input", str(input_path),
                            "--output", str(output_path),
                        ]
                        if mode == "Demo rules":
                            command.append("--demo")

                        result = subprocess.run(
                            command,
                            cwd=str(APP_DIR),
                            capture_output=True,
                            text=True,
                            timeout=900,
                        )
                        st.session_state.run_log = (result.stdout or "") + "\n" + (result.stderr or "")

                        if result.returncode != 0:
                            st.error("Analysis failed. Review the execution log below.")
                        elif not output_path.exists():
                            st.error("The pipeline completed without producing a report.")
                        else:
                            st.session_state.report = read_report(output_path)
                            st.success("Lead qualification completed successfully.")
                            st.rerun()

                except subprocess.TimeoutExpired:
                    st.error("Analysis timed out. Try a smaller batch of leads.")
                except Exception as exc:
                    st.error(f"Unable to complete analysis: {exc}")

    if st.session_state.run_log:
        with st.expander("Execution log"):
            st.code(st.session_state.run_log[-12000:])

elif page == "Results":
    st.markdown('<div class="section-title">Analysis results</div>', unsafe_allow_html=True)
    st.caption("Review qualification decisions, model reasoning and recommended actions.")

    if not report or not records:
        st.info("No results available yet. Add leads and run an analysis first.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        with c1:
            metric_card("PROCESSED", f"{total:,}", "Total records")
        with c2:
            metric_card("QUALIFIED", f"{qualified:,}", "Sales opportunities")
        with c3:
            metric_card("REJECTED", f"{rejected:,}", "Disqualified leads")
        with c4:
            metric_card("REVIEW", f"{review:,}", "Manual assessment")

        st.markdown("")
        results_df = pd.DataFrame(records)
        search = st.text_input("Search leads", placeholder="Search by contact or company")
        decision_values = sorted(results_df["decision"].dropna().astype(str).unique()) if "decision" in results_df else []
        selected = st.multiselect("Filter by decision", decision_values, default=decision_values)

        filtered = results_df.copy()
        if search:
            mask = filtered.astype(str).apply(
                lambda col: col.str.contains(search, case=False, na=False)
            ).any(axis=1)
            filtered = filtered[mask]
        if "decision" in filtered.columns:
            filtered = filtered[filtered["decision"].astype(str).isin(selected)]

        st.markdown(f"**Showing {len(filtered)} of {len(results_df)} leads**")
        st.dataframe(filtered, use_container_width=True, hide_index=True)

        st.download_button(
            "Download filtered results as CSV",
            filtered.to_csv(index=False).encode("utf-8"),
            file_name="lead_qualification_results.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.download_button(
            "Download complete report as JSON",
            json.dumps(report, indent=2, ensure_ascii=False).encode("utf-8"),
            file_name="lead_intelligence_report.json",
            mime="application/json",
            use_container_width=True,
        )

        st.divider()
        st.markdown('<div class="section-title">Lead decision details</div>', unsafe_allow_html=True)
        if len(results_df):
            options = list(range(len(results_df)))
            chosen = st.selectbox(
                "Select a lead",
                options,
                format_func=lambda i: (
                    str(results_df.iloc[i].get("name", "Unknown")) + " - " +
                    str(results_df.iloc[i].get("company", "Unknown"))
                ),
            )
            item = results_df.iloc[chosen].to_dict()
            st.markdown('<div class="panel">', unsafe_allow_html=True)
            st.markdown(f"**{item.get('name', 'Unknown')}**")
            st.caption(str(item.get("company", "")))
            d1, d2, d3 = st.columns(3)
            d1.metric("Decision", str(item.get("decision", "Not available")).title())
            d2.metric("Score", str(item.get("score", "Not available")))
            d3.metric("Priority", str(item.get("priority", item.get("priority_label", "Not assigned"))))
            st.markdown("**Reasoning**")
            st.write(item.get("reasoning", item.get("explanation", "No explanation provided.")))
            st.markdown("**Recommended outreach**")
            st.write(item.get("outreach_message", item.get("message", "No outreach message available.")))
            st.markdown('</div>', unsafe_allow_html=True)

st.divider()
st.caption("Lead Intelligence System | Business decision support | Review AI-generated recommendations before acting.")
