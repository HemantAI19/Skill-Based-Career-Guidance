import streamlit as st
import pandas as pd
from recommender.preprocessing import load_data, preprocess_jobs
import plotly.express as px

st.title(" Dashboard")

# Check if user logged in
if st.session_state.get("logged_in"):

    st.success(f"Welcome back, {st.session_state['username']} 🎉")

    # Load data
    job_skills_df, learning_resources_df = load_data()
    jobs_encoded_df, skills_encoded, skill_features, scaler = preprocess_jobs(job_skills_df)

    # --- Section 1: Overview ---
    st.header(" Quick Career Overview")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Job Roles", len(jobs_encoded_df['Job Title'].unique()))
    with col2:
        st.metric("Companies Covered", len(jobs_encoded_df['Company'].unique()))
    with col3:
        st.metric("Unique Skills", len(skill_features))

    # --- Section 2: Job Categories ---
    st.header(" Job Categories Distribution")
    job_cat_counts = jobs_encoded_df['Job Category'].value_counts().reset_index()
    job_cat_counts.columns = ["Category", "Count"]
    fig1 = px.bar(job_cat_counts, x="Category", y="Count", title="Jobs by Category", text="Count")
    st.plotly_chart(fig1, use_container_width=True)

    # --- Section 3: Top Skills in Demand ---
    st.header(" Top 10 In-Demand Skills")
    skill_counts = skills_encoded.sum().sort_values(ascending=False).head(10)
    skill_df = pd.DataFrame({"Skill": skill_counts.index, "Count": skill_counts.values})
    fig2 = px.bar(skill_df, x="Skill", y="Count", title="Top 10 Skills", text="Count")
    st.plotly_chart(fig2, use_container_width=True)

    # --- Section 4: Learning Resources Overview ---
    st.header(" Learning Resources Overview")
    top_learning = learning_resources_df['Skill'].value_counts().head(10).reset_index()
    top_learning.columns = ["Skill", "Resources Available"]
    fig3 = px.pie(top_learning, names="Skill", values="Resources Available", title="Top Skills with Learning Resources")
    st.plotly_chart(fig3, use_container_width=True)

    st.info("This dashboard gives an overview of available jobs, skills, and learning opportunities.")

else:
    st.warning(" Please login first to access your dashboard.")
