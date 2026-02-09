import streamlit as st
from auth.auth_utils import create_user_table, add_user, login_user


# PAGE CONFIG

st.set_page_config(page_title="Skill-Based Career Guidance", page_icon="", layout="wide")


# INIT DATABASE

create_user_table()


# SESSION STATE

if "logged_in" not in st.session_state:
    st.session_state['logged_in'] = False
if "username" not in st.session_state:
    st.session_state['username'] = None


# SIDEBAR AUTH MENU

menu = ["Login", "Signup"]
choice = st.sidebar.selectbox("Menu", menu)

if choice == "Signup":
    st.subheader("Create a New Account")
    new_user = st.text_input("Username")
    new_password = st.text_input("Password", type="password")
    if st.button("Signup"):
        if new_user and new_password:
            add_user(new_user, new_password)
            st.success(" Account created! Please login now.")
        else:
            st.error("Please enter both username and password.")

elif choice == "Login":
    st.subheader("Login to Your Account")
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        result = login_user(username, password)
        if result:
            st.session_state['logged_in'] = True
            st.session_state['username'] = username
            st.success(f"🎉 Welcome {username}!")
            st.experimental_rerun()
        else:
            st.error(" Incorrect Username/Password")


# LOGGED IN STATE

if st.session_state['logged_in']:
    st.sidebar.success(f" {st.session_state['username']} is logged in")

    if st.sidebar.button("Logout"):
        st.session_state['logged_in'] = False
        st.session_state['username'] = None
        st.experimental_rerun()

    st.title(" Campus Recruitment Training And Guidance System")
    st.info("Use the sidebar navigation to explore different pages:")
    st.markdown("""
    - Dashboard  
    - Recommendations  
    - Learning Resources  
    - Profile  
 
    """)
else:
    st.warning("Please **login** or **signup** to access the career guidance pages.")
