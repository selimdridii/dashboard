# job_dashboard.py
import streamlit as st
import pandas as pd
import plotly.express as px
import ast
from datetime import datetime

# -----------------------------
# Page Configuration
# -----------------------------
st.set_page_config(
    page_title="Data Science Jobs Dashboard",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .main {
        padding-top: 2rem;
    }
    .stMetric {
        background-color: #0B81B3;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    h1 {
        color: #1f77b4;
        padding-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)


# -----------------------------
# Load Data
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("data_science_job_posts_2025.csv")

    # Clean salary (take first number if range)
    df["salary_clean"] = df["salary"].str.extract(r'(\d+[\.,]?\d*)')
    df["salary_clean"] = pd.to_numeric(
        df["salary_clean"].str.replace("€", "").str.replace(",", ""),
        errors="coerce"
    )

    # Extract posting date if available
    if "date_posted" in df.columns:
        df["date_posted"] = pd.to_datetime(df["date_posted"], errors="coerce")

    return df


df = load_data()

# -----------------------------
# Header
# -----------------------------
st.title("💼 Data Science Job Market 2025 Dashboard")
st.markdown("*Explore trends, salaries, and in-demand skills in the data science job market*")
st.divider()

# -----------------------------
# Sidebar Filters
# -----------------------------
st.sidebar.header("🔍 Filter Jobs")

# Industry filter
industries = df["industry"].dropna().unique().tolist()
selected_industries = st.sidebar.multiselect(
    "Select Industry:",
    options=sorted(industries),
    default=industries
)

# Work mode filter
status_options = df["status"].dropna().unique().tolist()
selected_status = st.sidebar.multiselect(
    "Select Work Mode:",
    options=sorted(status_options),
    default=status_options
)

# Seniority filter
seniority_options = df["seniority_level"].dropna().unique().tolist()
selected_seniority = st.sidebar.multiselect(
    "Select Seniority:",
    options=sorted(seniority_options),
    default=seniority_options
)

# Salary range filter
st.sidebar.subheader("💰 Salary Range (€)")
salary_data = df["salary_clean"].dropna()
if not salary_data.empty:
    min_salary = int(salary_data.min())
    max_salary = int(salary_data.max())
    salary_range = st.sidebar.slider(
        "Select salary range:",
        min_value=min_salary,
        max_value=max_salary,
        value=(min_salary, max_salary)
    )
else:
    salary_range = (0, 0)

# Apply filters
filtered_df = df[
    (df["industry"].isin(selected_industries)) &
    (df["status"].isin(selected_status)) &
    (df["seniority_level"].isin(selected_seniority))
    ]

# Apply salary filter
if salary_range != (0, 0):
    filtered_df = filtered_df[
        (filtered_df["salary_clean"] >= salary_range[0]) &
        (filtered_df["salary_clean"] <= salary_range[1])
        ]

st.sidebar.divider()
st.sidebar.info(f"📊 Showing {len(filtered_df)} of {len(df)} jobs")

# -----------------------------
# KPIs
# -----------------------------
st.subheader("📈 Key Metrics")

total_jobs = filtered_df.shape[0]
unique_companies = filtered_df["company"].nunique()
avg_salary = round(filtered_df["salary_clean"].mean(), 2) if not filtered_df["salary_clean"].isna().all() else 0
median_salary = round(filtered_df["salary_clean"].median(), 2) if not filtered_df["salary_clean"].isna().all() else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Job Posts", f"{total_jobs:,}")
col2.metric("Hiring Companies", unique_companies)
col3.metric("Avg Salary (€)", f"{avg_salary:,.0f}")
col4.metric("Median Salary (€)", f"{median_salary:,.0f}")

st.divider()

# -----------------------------
# Visualizations
# -----------------------------
if not filtered_df.empty:

    # Row 1: Industry and Work Mode
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🏢 Jobs by Industry")
        jobs_by_industry = filtered_df["industry"].value_counts().reset_index()
        jobs_by_industry.columns = ["Industry", "Job Count"]
        fig_industry = px.bar(
            jobs_by_industry.head(15),
            x="Job Count",
            y="Industry",
            orientation='h',
            title="Top 15 Industries",
            color="Job Count",
            color_continuous_scale="Blues"
        )
        fig_industry.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_industry, use_container_width=True)

    with col2:
        st.subheader("🏠 Work Mode Distribution")
        status_counts = filtered_df["status"].value_counts()
        fig_status = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Remote vs Hybrid vs On-site",
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Set3
        )
        fig_status.update_layout(height=400)
        st.plotly_chart(fig_status, use_container_width=True)

    st.divider()

    # Row 2: Skills and Seniority
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("🎯 Top 10 In-Demand Skills")
        skills_series = []
        for skills in filtered_df["skills"].dropna():
            try:
                skills_list = ast.literal_eval(skills) if isinstance(skills, str) else []
                skills_series.extend(skills_list)
            except:
                pass

        if skills_series:
            skills_df = pd.Series(skills_series).value_counts().reset_index().head(10)
            skills_df.columns = ["Skill", "Count"]
            fig_skills = px.bar(
                skills_df,
                x="Count",
                y="Skill",
                orientation='h',
                color="Count",
                color_continuous_scale="Viridis"
            )
            fig_skills.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_skills, use_container_width=True)
        else:
            st.info("No skills data available for selected filters")

    with col2:
        st.subheader("👔 Jobs by Seniority Level")
        seniority_counts = filtered_df["seniority_level"].value_counts().reset_index()
        seniority_counts.columns = ["Seniority", "Count"]
        fig_seniority = px.bar(
            seniority_counts,
            x="Seniority",
            y="Count",
            color="Count",
            color_continuous_scale="Oranges"
        )
        fig_seniority.update_layout(showlegend=False, height=400)
        st.plotly_chart(fig_seniority, use_container_width=True)

    st.divider()

    # Row 3: Salary Analysis
    st.subheader("💰 Salary Analysis")

    salary_data = filtered_df[filtered_df["salary_clean"].notna()]

    if not salary_data.empty:
        col1, col2 = st.columns(2)

        with col1:
            # Salary distribution
            fig_salary_dist = px.histogram(
                salary_data,
                x="salary_clean",
                nbins=30,
                title="Salary Distribution",
                labels={"salary_clean": "Salary (€)"},
                color_discrete_sequence=["#636EFA"]
            )
            fig_salary_dist.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_salary_dist, use_container_width=True)

        with col2:
            # Average salary by seniority
            salary_by_seniority = salary_data.groupby("seniority_level")["salary_clean"].mean().reset_index()
            salary_by_seniority.columns = ["Seniority", "Avg Salary"]
            salary_by_seniority = salary_by_seniority.sort_values("Avg Salary", ascending=False)

            fig_salary_seniority = px.bar(
                salary_by_seniority,
                x="Seniority",
                y="Avg Salary",
                title="Average Salary by Seniority Level",
                color="Avg Salary",
                color_continuous_scale="Greens"
            )
            fig_salary_seniority.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_salary_seniority, use_container_width=True)
    else:
        st.info("No salary data available for selected filters")

    st.divider()

    # Row 4: Top Companies
    st.subheader("🏆 Top Hiring Companies")
    top_companies = filtered_df["company"].value_counts().reset_index().head(10)
    top_companies.columns = ["Company", "Job Openings"]

    fig_companies = px.bar(
        top_companies,
        x="Job Openings",
        y="Company",
        orientation='h',
        title="Top 10 Companies by Job Openings",
        color="Job Openings",
        color_continuous_scale="Plasma"
    )
    fig_companies.update_layout(showlegend=False, height=400)
    st.plotly_chart(fig_companies, use_container_width=True)

    st.divider()

    # Data Table
    st.subheader("📋 Filtered Job Listings")

    # Select columns to display
    display_columns = ["company", "job_title", "industry", "seniority_level", "status", "salary", "location"]
    available_columns = [col for col in display_columns if col in filtered_df.columns]

    display_df = filtered_df[available_columns].copy()

    # Add search functionality
    search_term = st.text_input("🔍 Search by company or job title:", "")
    if search_term:
        mask = display_df.apply(lambda row: row.astype(str).str.contains(search_term, case=False).any(), axis=1)
        display_df = display_df[mask]

    st.dataframe(
        display_df,
        use_container_width=True,
        height=400
    )

    # Download button
    csv = filtered_df.to_csv(index=False)
    st.download_button(
        label="📥 Download Filtered Data as CSV",
        data=csv,
        file_name=f"filtered_jobs_{datetime.now().strftime('%Y%m%d')}.csv",
        mime="text/csv"
    )

else:
    st.warning("⚠️ No data available for selected filters. Please adjust your filter criteria.")
    st.info("Try selecting more industries, work modes, or seniority levels from the sidebar.")

# Footer
st.divider()
st.markdown("*Dashboard created by Selim Dridi • Data Science Jobs 2025*")