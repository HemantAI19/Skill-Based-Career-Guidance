import streamlit as st
from recommender.preprocessing import load_data

st.title("Learning Resources")

if st.session_state.get("logged_in"):
    _, learning_resources_df = load_data()

    skills = sorted(learning_resources_df['Skill'].unique())
    selected_skill = st.selectbox("Select a skill to learn:", skills)

    resources = learning_resources_df[learning_resources_df['Skill'] == selected_skill]['Learning Resource'].values
    if len(resources) > 0:
        st.markdown(f"### Resources for **{selected_skill}**")
        for r in resources:
            st.markdown(f"- {r}")
    else:
        st.warning("No resources available for this skill.")
else:
    st.warning("⚠️ Please login first to access learning resources.")
