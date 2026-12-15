"""
Maternal and Child Health Data Dashboard for Local Clinics
Adapted to the user's Google Forms response CSV.

Install:
    pip install streamlit pandas numpy matplotlib seaborn openpyxl
Run:
    python -m streamlit run maternal_child_health_dashboard.py

Privacy note:
- The uploaded form contains a Username/email field. It is excluded from the dashboard.
- Do not publish raw responses or upload identifiable health information.
- This is a survey analytics/awareness dashboard, not a clinical diagnosis system.
"""
from pathlib import Path
import re
import io
import warnings

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns

warnings.filterwarnings("ignore")
st.set_page_config(
    page_title="Maternal & Child Health Dashboard",
    page_icon="🩺",
    layout="wide"
)

# -------------------- DESIGN --------------------
st.markdown("""
<style>
.stApp {
 background: radial-gradient(circle at 10% 6%, rgba(14,165,233,.18), transparent 27%),
             radial-gradient(circle at 90% 10%, rgba(16,185,129,.15), transparent 25%),
             linear-gradient(135deg,#08111f 0%,#0b1728 50%,#102238 100%);
 color:#e7eef8;
}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#101f33,#0a1423);}
[data-testid="stSidebar"] * {color:#e7eef8;}
h1,h2,h3,h4 {color:#f3f8ff !important;letter-spacing:-.02em;}
p,label,.stMarkdown,[data-testid="stCaptionContainer"] {color:#c7d5e7;}
[data-testid="stMetric"] {
 background:linear-gradient(145deg,rgba(22,42,65,.96),rgba(13,29,47,.96));
 border:1px solid rgba(125,211,252,.20);padding:16px 18px;border-radius:15px;
 box-shadow:0 10px 28px rgba(0,0,0,.16);
}
[data-testid="stExpander"] {background:rgba(15,31,50,.72);border:1px solid rgba(148,163,184,.20);border-radius:14px;}
.stButton>button {background:linear-gradient(90deg,#0284c7,#059669);color:white;border:0;border-radius:10px;font-weight:700;}
.health-hero {padding:27px 30px;margin:8px 0 22px;border-radius:22px;
 background:linear-gradient(115deg,rgba(2,132,199,.22),rgba(5,150,105,.16)),rgba(12,27,44,.92);
 border:1px solid rgba(125,211,252,.25);box-shadow:0 18px 42px rgba(0,0,0,.18);}
.health-hero .eyebrow {color:#67e8f9;font-size:.8rem;font-weight:800;letter-spacing:.14em;text-transform:uppercase;}
.health-hero h1 {font-size:clamp(1.8rem,3vw,2.7rem);margin:8px 0;}
.health-hero p {color:#c7d5e7;margin-bottom:0;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="health-hero">
  <div class="eyebrow">Community health • Survey insights • Local clinics</div>
  <h1>🩺 Maternal & Child Health Dashboard</h1>
  <p>Understand community awareness, maternal check-ups, child health services, clinic experience, and priorities for better local healthcare.</p>
</div>
""", unsafe_allow_html=True)

st.warning("This dashboard analyses survey responses for an educational project. It is not a medical diagnosis or clinical decision tool. Percentages describe respondents only and should not be generalised to the entire community.")

# -------------------- FILE LOADING --------------------
DEFAULT_FILE = "Untitled form.csv"

def load_data(uploaded_file):
    suffix = Path(uploaded_file.name).suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(uploaded_file)
    if suffix in (".xlsx", ".xls"):
        return pd.read_excel(uploaded_file)
    raise ValueError("Please upload a CSV or Excel file.")

def norm(text):
    return re.sub(r"[^a-z0-9]+", "", str(text).lower())

def find_col(columns, phrase):
    key = norm(phrase)
    for col in columns:
        if key in norm(col):
            return col
    return None

def split_multi(series):
    """Split semicolon-separated checkbox answers into individual selections."""
    vals = []
    for value in series.dropna().astype(str):
        for item in value.split(";"):
            item = item.strip()
            if item and item.lower() not in {"nan", "not applicable", "n/a"}:
                vals.append(item)
    return pd.Series(vals, dtype="object")

def response_counts(series, include_na=False):
    s = series.copy()
    if include_na:
        s = s.fillna("Not answered")
    else:
        s = s.dropna()
    return s.astype(str).str.strip().value_counts()

def show_bar(series, title, xlabel="Number of responses", horizontal=False, top_n=15):
    counts = response_counts(series).head(top_n)
    if counts.empty:
        st.info("There are no recorded responses for this question.")
        return
    fig, ax = plt.subplots(figsize=(9, max(3.5, min(7, len(counts) * .42))))
    if horizontal:
        counts.sort_values().plot(kind="barh", ax=ax)
        ax.set_xlabel(xlabel)
    else:
        counts.plot(kind="bar", ax=ax)
        ax.set_ylabel(xlabel)
        plt.xticks(rotation=30, ha="right")
    ax.set_title(title)
    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

# Sidebar: upload the response file
st.sidebar.header("📁 Survey data")
uploaded = st.sidebar.file_uploader(
    "Upload your response CSV / Excel",
    type=["csv", "xlsx", "xls"],
    help="Upload the Google Forms responses export."
)

try:
    if uploaded is not None:
        raw_df = load_data(uploaded)
        active_name = uploaded.name
    else:
        local_path = Path(__file__).with_name(DEFAULT_FILE)
        if not local_path.exists():
            st.info("Upload your Google Forms response CSV using the sidebar to load the dashboard.")
            st.markdown("**Expected file:** your Google Forms responses export, such as `Untitled form.csv`.")
            st.stop()
        raw_df = pd.read_csv(local_path)
        active_name = local_path.name
except Exception as exc:
    st.error(f"Could not read the response file: {exc}")
    st.stop()

raw_df.columns = [str(c).strip() for c in raw_df.columns]
raw_df = raw_df.dropna(how="all").copy()

# Remove direct identifiers (including the Google Forms Username/email column).
id_cols = [c for c in raw_df.columns if any(t in norm(c) for t in
          ["username", "email", "emailaddress", "firstname", "lastname", "fullname", "phone", "mobile", "address"])]
df = raw_df.drop(columns=id_cols, errors="ignore").copy()

# Find columns from the actual form question text.
age_col = find_col(df.columns, "what is your age group")
gender_col = find_col(df.columns, "what is your gender")
education_col = find_col(df.columns, "what is your education")
occupation_col = find_col(df.columns, "what do you do")
awareness_col = find_col(df.columns, "know about the regular health check-ups")
anc_freq_col = find_col(df.columns, "how often did you go for a health check-up")
preg_services_col = find_col(df.columns, "what services did you get during pregnancy")
barriers_col = find_col(df.columns, "what problems do people face")
postnatal_col = find_col(df.columns, "after delivery, did the mother")
vaccination_col = find_col(df.columns, "is your child's vaccination complete")
child_checkup_col = find_col(df.columns, "how often do you take your child")
growth_check_col = find_col(df.columns, "does your child's height and weight")
nutrition_col = find_col(df.columns, "problem related to weight or nutrition")
child_services_col = find_col(df.columns, "which services have you used for your child")
rating_col = find_col(df.columns, "rate the services at your local clinic")
medicines_col = find_col(df.columns, "are medicines usually available")
information_freq_col = find_col(df.columns, "how often does your local clinic give information")
dashboard_wants_col = find_col(df.columns, "what information would you like to see")
dashboard_belief_col = find_col(df.columns, "dashboard can help improve")
improvement_col = find_col(df.columns, "what do you think can be improved")
timestamp_col = find_col(df.columns, "timestamp")

if timestamp_col:
    df[timestamp_col] = pd.to_datetime(df[timestamp_col], errors="coerce")

st.sidebar.success("Responses loaded")
st.sidebar.caption(f"File: {active_name}")
st.sidebar.metric("Survey responses", f"{len(df):,}")
st.sidebar.metric("Questions / fields", f"{len(df.columns):,}")

# -------------------- OVERVIEW --------------------
st.header("📊 01 · Survey Overview")
m1, m2, m3, m4 = st.columns(4)
m1.metric("Total responses", f"{len(df):,}")
m2.metric("Survey questions", f"{len(df.columns):,}")
m3.metric("Duplicate response rows", f"{int(df.duplicated().sum()):,}")
m4.metric("Missing answer cells", f"{int(df.isna().sum().sum()):,}")

if timestamp_col and df[timestamp_col].notna().any():
    first_date = df[timestamp_col].min().strftime("%d %b %Y")
    last_date = df[timestamp_col].max().strftime("%d %b %Y")
    st.caption(f"Response date range: {first_date} – {last_date}")

with st.expander("Preview responses (identifiers removed)", expanded=True):
    st.dataframe(df.head(30), use_container_width=True)

with st.expander("Data quality report"):
    quality = pd.DataFrame({
        "Data type": df.dtypes.astype(str),
        "Missing responses": df.isna().sum(),
        "Missing (%)": (df.isna().mean() * 100).round(1),
        "Unique answers": df.nunique(dropna=True)
    }).sort_values("Missing (%)", ascending=False)
    st.dataframe(quality, use_container_width=True)

# -------------------- RESPONDENT PROFILE --------------------
st.header("👥 02 · Respondent Profile")
profile_cols = st.columns(2)
with profile_cols[0]:
    if age_col:
        show_bar(df[age_col], "Respondents by age group", horizontal=True)
    else:
        st.info("Age group question not detected.")
with profile_cols[1]:
    if gender_col:
        show_bar(df[gender_col], "Respondents by gender", horizontal=True)
    else:
        st.info("Gender question not detected.")

profile_cols2 = st.columns(2)
with profile_cols2[0]:
    if education_col:
        show_bar(df[education_col], "Education profile", horizontal=True)
with profile_cols2[1]:
    if occupation_col:
        show_bar(df[occupation_col], "Occupation profile", horizontal=True)

# -------------------- MATERNAL HEALTH --------------------
st.header("🤱 03 · Maternal Health")
a, b = st.columns(2)
with a:
    if awareness_col:
        show_bar(df[awareness_col], "Awareness of regular pregnancy check-ups", horizontal=True)
    else:
        st.info("Pregnancy-check-up awareness question not found.")
with b:
    if anc_freq_col:
        show_bar(df[anc_freq_col], "Frequency of pregnancy health check-ups", horizontal=True)
    else:
        st.info("Pregnancy check-up frequency question not found.")

if postnatal_col:
    show_bar(df[postnatal_col], "Post-delivery maternal health check-up", horizontal=True)

if preg_services_col:
    st.subheader("Services received during pregnancy")
    services = split_multi(df[preg_services_col])
    if not services.empty:
        show_bar(services, "Most reported pregnancy services", horizontal=True)
    else:
        st.info("No pregnancy services were recorded in the responses.")

if barriers_col:
    st.subheader("Reported barriers to accessing pregnancy care")
    barriers = split_multi(df[barriers_col])
    if not barriers.empty:
        show_bar(barriers, "Barriers selected by respondents", horizontal=True)
    else:
        st.info("No barriers were recorded.")

# -------------------- CHILD HEALTH --------------------
st.header("👶 04 · Child Health")
c1, c2 = st.columns(2)
with c1:
    if vaccination_col:
        show_bar(df[vaccination_col], "Child vaccination completion", horizontal=True)
    else:
        st.info("Vaccination question not detected.")
with c2:
    if child_checkup_col:
        show_bar(df[child_checkup_col], "Frequency of child health check-ups", horizontal=True)
    else:
        st.info("Child check-up frequency question not detected.")

c3, c4 = st.columns(2)
with c3:
    if growth_check_col:
        show_bar(df[growth_check_col], "Child height and weight monitoring", horizontal=True)
with c4:
    if nutrition_col:
        show_bar(df[nutrition_col], "Reported child weight / nutrition concerns", horizontal=True)

if child_services_col:
    st.subheader("Local clinic services used for children")
    child_services = split_multi(df[child_services_col])
    if not child_services.empty:
        show_bar(child_services, "Most reported child services", horizontal=True)

# -------------------- CLINIC EXPERIENCE --------------------
st.header("🏥 05 · Local Clinic Service Experience")
clinic_cols = st.columns(2)
with clinic_cols[0]:
    if rating_col:
        show_bar(df[rating_col], "Rating of local clinic services", horizontal=True)
    else:
        st.info("Clinic service rating question not detected.")
with clinic_cols[1]:
    if medicines_col:
        show_bar(df[medicines_col], "Availability of medicines", horizontal=True)
    else:
        st.info("Medicine availability question not detected.")

if information_freq_col:
    show_bar(df[information_freq_col], "How often clinics share maternal and child health information", horizontal=True)

# -------------------- DASHBOARD PREFERENCES --------------------
st.header("📈 06 · Community Dashboard Preferences")
p1, p2 = st.columns(2)
with p1:
    if dashboard_belief_col:
        show_bar(df[dashboard_belief_col], "Can a dashboard improve local health services?", horizontal=True)
    else:
        st.info("Dashboard usefulness question not detected.")
with p2:
    if dashboard_wants_col:
        selected = split_multi(df[dashboard_wants_col])
        if not selected.empty:
            show_bar(selected, "Information respondents want on the dashboard", horizontal=True)
        else:
            st.info("No dashboard information preferences were recorded.")

if improvement_col:
    st.subheader("Community suggestions for improvement")
    suggestions = df[improvement_col].dropna().astype(str).str.strip()
    suggestions = suggestions[suggestions.ne("")]
    if not suggestions.empty:
        with st.expander(f"Read {len(suggestions)} written suggestions"):
            for i, suggestion in enumerate(suggestions, start=1):
                st.markdown(f"**{i}.** {suggestion}")
        st.caption("Written comments are shown as submitted; themes should be coded manually or with a reviewed text-analysis method before making claims.")
    else:
        st.info("No written suggestions were submitted.")

# -------------------- FILTER / CROSS-TAB --------------------
st.header("🔍 07 · Compare Survey Answers")
available_questions = [c for c in df.columns if c != timestamp_col and df[c].notna().any()]
if len(available_questions) >= 2:
    left, right = st.columns(2)
    with left:
        row_question = st.selectbox("Rows / grouping question", available_questions, index=available_questions.index(awareness_col) if awareness_col in available_questions else 0)
    with right:
        default_col = vaccination_col if vaccination_col in available_questions else available_questions[min(1, len(available_questions)-1)]
        col_question = st.selectbox("Columns / compare question", available_questions, index=available_questions.index(default_col))
    if row_question != col_question:
        cross = pd.crosstab(
            df[row_question].fillna("Not answered").astype(str),
            df[col_question].fillna("Not answered").astype(str)
        )
        st.dataframe(cross, use_container_width=True)
        st.download_button(
            "Download comparison table (CSV)",
            data=cross.to_csv().encode("utf-8"),
            file_name="maternal_child_health_comparison.csv",
            mime="text/csv"
        )
    else:
        st.info("Choose two different questions to compare.")
else:
    st.info("At least two populated questions are needed for a comparison table.")

# -------------------- EXPORT / NOTES --------------------
st.header("📥 08 · Export & Interpretation")
cleaned = df.copy()
if timestamp_col:
    cleaned[timestamp_col] = cleaned[timestamp_col].astype("string")
st.download_button(
    "Download de-identified survey responses (CSV)",
    data=cleaned.to_csv(index=False).encode("utf-8"),
    file_name="maternal_child_health_responses_deidentified.csv",
    mime="text/csv"
)

with st.expander("Methodology, interpretation, and limitations"):
    st.markdown("""
    **Method:** This dashboard uses descriptive statistics, response-frequency charts, checkbox-response splitting, missing-value summaries, and cross-tabulation on the supplied Google Forms survey.

    **Interpretation:** Results represent the people who responded to this form. They do not necessarily represent every household or patient in the area. A blank or “Not applicable” response is not automatically a negative health outcome.

    **Machine learning:** This survey captures awareness, experiences, service use, and opinions. It does not by itself provide a validated clinical target for predicting maternal or child health risk. Therefore, this version focuses on survey analytics rather than creating an unsupported medical prediction model.

    **Privacy:** The Username/email column is excluded from the dashboard. Continue to avoid sharing raw identifiers or sensitive patient records.

    **Future scope:** With approved, de-identified clinic records and clearly defined indicators, the project could be extended to monitor service coverage, compare facilities, track trends over time, and evaluate follow-up completion. Clinical thresholds and interpretation must be supplied and reviewed by qualified health professionals.
    """)

st.caption("Maternal & Child Health Data Dashboard for Local Clinics • Survey-based student project")
