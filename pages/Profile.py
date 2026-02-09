import streamlit as st
from recommender.preprocessing import load_data, preprocess_jobs
from auth.auth_utils import save_user_skills, get_user_skills

st.title(" My Profile")

if st.session_state.get("logged_in"):
    username = st.session_state["username"]
    st.success(f"Logged in as **{username}** ")

    # --- Section 1: Basic Info ---
    st.header(" Account Information")
    st.markdown(f"- **Username:** {username}")
    st.markdown("- **Account Type:** Standard User")
    st.markdown("- **Status:** Active")

    st.divider()

    # --- Section 2: Skills Overview ---
    st.header(" My Skills Overview")

    # Load data
    job_skills_df, learning_resources_df = load_data()
    jobs_encoded_df, skills_encoded, skill_features, scaler = preprocess_jobs(job_skills_df)

    # Load user skills from DB
    user_skills = get_user_skills(username)

    if user_skills:
        st.markdown("###  Saved Skills")
        for skill in user_skills:
            st.markdown(f"- {skill}")
    else:
        st.info("You have not saved any skills yet.")

    # Update skills
    st.markdown("###  Add or Update Skills")
    selected = st.multiselect("Choose your skills:", options=list(skill_features), default=user_skills)
    if st.button(" Save Skills"):
        save_user_skills(username, selected)
        st.success("Skills updated successfully!")

    st.divider()

    # --- Section 3: Learning Progress ---
    st.header(" My Learning Progress")

    if user_skills:
        resources = learning_resources_df[learning_resources_df['Skill'].isin(user_skills)]
        if not resources.empty:
            st.markdown("### Recommended Resources for Your Skills")
            for skill, group in resources.groupby("Skill"):
                st.markdown(f"**{skill}:**")
                for res in group["Learning Resource"].values:
                    st.markdown(f"- {res}")
        else:
            st.info("No learning resources found for your saved skills.")
    else:
        st.warning(" Save some skills to see recommended learning resources.")

    st.divider()

    # --- Section 4: Danger Zone ---
    st.header(" Danger Zone")
    st.error("Delete Account (Coming Soon 🚧)")
    st.caption("In the future, you’ll be able to reset or delete your account here.")

else:
    st.warning(" Please login to access your profile.")
