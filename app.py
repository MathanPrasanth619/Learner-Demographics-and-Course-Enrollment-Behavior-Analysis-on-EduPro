import streamlit as st
import pandas as pd
import plotly.express as px
import os

st.set_page_config(page_title="EduPro Learner Analytics", page_icon="🎓", layout="wide")

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

AGE_BINS = [0, 17, 25, 35, 45, 200]
AGE_LABELS = ["<18", "18-25", "26-35", "36-45", "45+"]
CHART_HEIGHT = 460

# ---------------- Global styling ----------------
st.markdown("""
<style>
    section[data-testid="stSidebar"] {
        width: 340px !important;
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }
    .filter-card {
        background-color: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.12);
        border-radius: 12px;
        padding: 14px 16px 4px 16px;
        margin-bottom: 16px;
    }
    .filter-card-title {
        font-size: 0.95rem;
        font-weight: 700;
        margin-bottom: 6px;
        opacity: 0.9;
    }
    span[data-baseweb="tag"] {
        font-size: 1rem !important;
        padding: 6px 10px !important;
        height: auto !important;
        border-radius: 8px !important;
    }
    span[data-baseweb="tag"] span {
        font-size: 1rem !important;
    }
    div[data-baseweb="select"] {
        font-size: 1.05rem !important;
    }
    div[data-baseweb="select"] > div {
        min-height: 46px !important;
    }
    label[data-testid="stWidgetLabel"] p {
        font-size: 1rem !important;
        font-weight: 600 !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background-color: rgba(255,255,255,0.03);
        padding: 10px;
        border-radius: 14px;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .stTabs button[role="tab"] {
        padding: 16px 26px !important;
        border-radius: 10px !important;
        color: rgba(255,255,255,0.65) !important;
        min-height: 60px !important;
    }
    .stTabs button[role="tab"] * {
        font-size: 1.4rem !important;
        font-weight: 800 !important;
        line-height: 1.4 !important;
    }
    .stTabs button[aria-selected="true"] {
        background-color: rgba(76, 110, 245, 0.25) !important;
    }
    .stTabs button[aria-selected="true"] * {
        color: #ffffff !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #4C6EF5 !important;
        height: 5px !important;
    }
    .stTabs [data-baseweb="tab-border"] {
        display: none;
    }
    div[data-testid="stMetric"] {
        background-color: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.10);
        border-radius: 12px;
        padding: 14px 16px;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.8rem;
    }
    h2, h3 {
        margin-top: 0.4rem;
    }
    div[data-testid="stVerticalBlock"] h3 {
        font-size: 1.4rem !important;
        font-weight: 700 !important;
        border-left: 4px solid #4C6EF5;
        padding-left: 12px;
        margin-bottom: 0.8rem !important;
    }
    .main .block-container {
        padding-top: 2rem;
        padding-left: 3rem;
        padding-right: 3rem;
        max-width: 1500px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_data():
    users = pd.read_csv(os.path.join(DATA_DIR, "Users.csv"))
    courses = pd.read_csv(os.path.join(DATA_DIR, "Courses.csv"))
    transactions = pd.read_csv(os.path.join(DATA_DIR, "Transactions.csv"))

    users["AgeGroup"] = pd.cut(users["Age"], bins=AGE_BINS, labels=AGE_LABELS, right=True)
    transactions["TransactionDate"] = pd.to_datetime(transactions["TransactionDate"], errors="coerce")

    merged = transactions.merge(users, on="UserID", how="left").merge(courses, on="CourseID", how="left")
    return users, courses, transactions, merged


users, courses, transactions, merged_all = load_data()

# ---------------- Sidebar: redesigned filter panel ----------------
st.sidebar.markdown("## 🎓 EduPro Analytics")
st.sidebar.caption("Learner Demographics & Course Enrollment Behavior")
st.sidebar.divider()
st.sidebar.markdown("### 🔍 Filters")

st.sidebar.markdown('<div class="filter-card"><div class="filter-card-title">👤 Learner Profile</div>', unsafe_allow_html=True)
age_group_filter = st.sidebar.multiselect(
    "Age Group", options=AGE_LABELS, default=AGE_LABELS, label_visibility="visible"
)
gender_filter = st.sidebar.multiselect(
    "Gender", options=sorted(users["Gender"].dropna().unique()),
    default=sorted(users["Gender"].dropna().unique())
)
st.sidebar.markdown('</div>', unsafe_allow_html=True)

st.sidebar.markdown('<div class="filter-card"><div class="filter-card-title">📚 Course Attributes</div>', unsafe_allow_html=True)
category_filter = st.sidebar.multiselect(
    "Course Category", options=sorted(courses["CourseCategory"].dropna().unique()),
    default=sorted(courses["CourseCategory"].dropna().unique())
)
level_filter = st.sidebar.multiselect(
    "Course Level", options=sorted(courses["CourseLevel"].dropna().unique()),
    default=sorted(courses["CourseLevel"].dropna().unique())
)
st.sidebar.markdown('</div>', unsafe_allow_html=True)

if st.sidebar.button("↺ Reset all filters", use_container_width=True):
    st.rerun()

filtered_users = users[users["AgeGroup"].isin(age_group_filter) & users["Gender"].isin(gender_filter)]

merged = merged_all[
    merged_all["AgeGroup"].isin(age_group_filter)
    & merged_all["Gender"].isin(gender_filter)
    & merged_all["CourseCategory"].isin(category_filter)
    & merged_all["CourseLevel"].isin(level_filter)
]

# ---------------- Header ----------------
st.title("EduPro: Learner Demographics & Course Enrollment Behavior")
st.caption("Foundational learner intelligence to move EduPro from intuition-driven to data-driven decisions.")

# ---------------- KPI Row ----------------
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Learners", f"{len(filtered_users):,}")
k2.metric("Filtered Enrollments", f"{len(merged):,}")
top_gender = filtered_users["Gender"].value_counts().idxmax() if len(filtered_users) else "-"
k3.metric("Largest Gender Group", top_gender)
top_age_group = filtered_users["AgeGroup"].value_counts().idxmax() if len(filtered_users) else "-"
k4.metric("Largest Age Group", str(top_age_group))

st.divider()

tabs = st.tabs([
    "👥 Demographics",
    "📊 Age & Gender Deep Dive",
    "📚 Course Enrollment",
    "🔥 Demographics × Course Preference",
    "🧭 Behavioral Insights",
])

# --- Tab 1: Demographics overview ---
with tabs[0]:
    c1, c2 = st.columns([1.3, 1])
    with c1:
        st.subheader("Age Distribution")
        fig = px.histogram(filtered_users, x="Age", nbins=25, color_discrete_sequence=["#4C6EF5"])
        fig.update_layout(bargap=0.05, xaxis_title="Age", yaxis_title="Learners", height=CHART_HEIGHT)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("Gender Distribution")
        gender_counts = filtered_users["Gender"].value_counts().reset_index()
        gender_counts.columns = ["Gender", "Count"]
        fig = px.pie(gender_counts, names="Gender", values="Count", hole=0.45,
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(height=CHART_HEIGHT)
        st.plotly_chart(fig, use_container_width=True)

    st.subheader("Learners by Age Group")
    age_group_counts = filtered_users["AgeGroup"].value_counts().reindex(AGE_LABELS).reset_index()
    age_group_counts.columns = ["AgeGroup", "Count"]
    fig = px.bar(age_group_counts, x="AgeGroup", y="Count", color="AgeGroup", text="Count",
                 color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(showlegend=False, height=CHART_HEIGHT)
    st.plotly_chart(fig, use_container_width=True)

# --- Tab 2: Age x Gender deep dive ---
with tabs[1]:
    c1, c2 = st.columns([1.3, 1])
    with c1:
        st.subheader("Age Group vs Gender")
        cross = pd.crosstab(filtered_users["AgeGroup"], filtered_users["Gender"]).reindex(AGE_LABELS)
        fig = px.bar(cross, barmode="group", color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(xaxis_title="Age Group", yaxis_title="Learners", legend_title="Gender", height=CHART_HEIGHT)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("Age Group Share by Gender (%)")
        cross_pct = (pd.crosstab(filtered_users["AgeGroup"], filtered_users["Gender"], normalize="columns") * 100).reindex(AGE_LABELS)
        st.dataframe(cross_pct.round(1), use_container_width=True, height=CHART_HEIGHT)

    with st.expander("View raw filtered learner data"):
        st.dataframe(filtered_users, use_container_width=True)

# --- Tab 3: Course Enrollment ---
with tabs[2]:
    st.subheader("Enrollments by Course Category")
    cat_counts = merged["CourseCategory"].value_counts().reset_index()
    cat_counts.columns = ["CourseCategory", "Enrollments"]
    fig = px.bar(cat_counts.sort_values("Enrollments"), x="Enrollments", y="CourseCategory",
                 orientation="h", color="CourseCategory")
    fig.update_layout(showlegend=False, height=CHART_HEIGHT)
    st.plotly_chart(fig, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("Enrollments by Course Type")
        fig = px.pie(merged, names="CourseType", hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel)
        fig.update_layout(height=CHART_HEIGHT)
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        st.subheader("Enrollments by Course Level")
        fig = px.pie(merged, names="CourseLevel", hole=0.4, color_discrete_sequence=px.colors.qualitative.Pastel1)
        fig.update_layout(height=CHART_HEIGHT)
        st.plotly_chart(fig, use_container_width=True)

# --- Tab 4: Demographics x Course Preference ---
with tabs[3]:
    st.subheader("Age Group vs Course Category (Heatmap)")
    heat = pd.crosstab(merged["AgeGroup"], merged["CourseCategory"])
    fig = px.imshow(heat, text_auto=True, color_continuous_scale="Blues", aspect="auto")
    fig.update_layout(height=CHART_HEIGHT + 40)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Gender vs Course Level")
    heat2 = pd.crosstab(merged["Gender"], merged["CourseLevel"])
    fig = px.imshow(heat2, text_auto=True, color_continuous_scale="Purples", aspect="auto")
    fig.update_layout(height=CHART_HEIGHT)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Gender vs Course Category (Gender-Based Course Preference)")
    heat3 = pd.crosstab(merged["Gender"], merged["CourseCategory"])
    fig = px.imshow(heat3, text_auto=True, color_continuous_scale="Greens", aspect="auto")
    fig.update_layout(height=CHART_HEIGHT + 40)
    st.plotly_chart(fig, use_container_width=True)

# --- Tab 5: Behavioral Insights ---
with tabs[4]:
    per_learner = merged.groupby("UserID").size()
    c1, c2 = st.columns(2)
    c1.metric("Avg Courses / Active Learner", f"{per_learner.mean():.2f}" if len(per_learner) else "0")
    c2.metric("Active Learners", f"{per_learner.shape[0]:,}")

    st.subheader("Average Courses Taken per Learner")
    fig = px.histogram(per_learner, nbins=20, labels={"value": "Courses per Learner"})
    fig.update_layout(showlegend=False, height=CHART_HEIGHT)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Course Level Preference by Age Group (%)")
    level_by_age = (pd.crosstab(merged["AgeGroup"], merged["CourseLevel"], normalize="index") * 100).reindex(AGE_LABELS)
    st.dataframe(level_by_age.round(1), use_container_width=True)

st.divider()
st.caption("EduPro Learner Demographics and Course Enrollment Behavior Analysis · Built with Streamlit")
