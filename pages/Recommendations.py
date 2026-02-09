import streamlit as st
import numpy as np
from recommender.preprocessing import load_data, preprocess_jobs
from recommender.model import train_models, recommend_jobs, suggest_clusters
from auth.auth_utils import save_user_skills, get_user_skills

st.title(" Job Recommendations")

if st.session_state.get("logged_in"):
    username = st.session_state["username"]

    # Load data
    job_skills_df, learning_resources_df = load_data()
    jobs_encoded_df, skills_encoded, skill_features, scaler = preprocess_jobs(job_skills_df)

    # Train models
    kmeans, knn_model, clusters = train_models(scaler.transform(jobs_encoded_df[skill_features]))
    jobs_encoded_df["Cluster"] = clusters

    # Load user's saved skills from DB
    saved_skills = get_user_skills(username)

    all_skills = list(skill_features)
    user_skills_input = st.multiselect(
        " Select Your Current Skills:",
        options=all_skills,
        default=saved_skills
    )
    career_goal_input = st.selectbox(
        " Select Your Career Goal:",
        options=sorted(jobs_encoded_df['Job Title'].unique())
    )

    if st.button(" Analyze My Fit"):
        # Save selected skills to DB
        save_user_skills(username, user_skills_input)
        st.success(" Your skills have been saved to your profile!")

        # Encode user skills
        user_skills_encoded = np.zeros(len(skill_features))
        for idx, skill in enumerate(skill_features):
            if skill in user_skills_input:
                user_skills_encoded[idx] = 1

        user_skills_scaled = scaler.transform([user_skills_encoded])

        # Match percentage
        goal_jobs = jobs_encoded_df[jobs_encoded_df['Job Title'].str.contains(career_goal_input, case=False)]
        goal_skills = goal_jobs[skill_features].mean().values if len(goal_jobs) > 0 else jobs_encoded_df[skill_features].mean().values
        match_percent = (np.sum((user_skills_encoded * goal_skills)) / np.sum(goal_skills)) * 100
        st.subheader(f" You match **{match_percent:.2f}%** of the skills required for {career_goal_input}")

        # Missing skills
        missing_skills = [skill_features[idx] for idx, val in enumerate(goal_skills) if val > 0 and user_skills_encoded[idx] == 0]
        st.subheader(" Skills You Still Need:")
        st.write(missing_skills if missing_skills else " You have all required skills!")

        # Closest jobs
        st.subheader(" Closest Matching Jobs:")
        rec_jobs = recommend_jobs(knn_model, user_skills_scaled, jobs_encoded_df)
        for job in rec_jobs:
            st.markdown(job)

        # Clusters
        top_fields, top_titles = suggest_clusters(kmeans, user_skills_scaled, jobs_encoded_df)
        st.subheader(" Fields You May Fit Into:")
        for field in top_fields:
            st.markdown(f"- {field}")

        st.subheader(" Common Job Titles in Your Skill Cluster:")
        for title in top_titles:
            st.markdown(f"- {title}")

else:
    st.warning(" Please login first to access job recommendations.")
