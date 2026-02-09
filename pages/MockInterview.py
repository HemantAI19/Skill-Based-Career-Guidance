import streamlit as st
import google.generativeai as genai
import sounddevice as sd
import numpy as np
import tempfile, wave, os, json, re
import pandas as pd
import matplotlib.pyplot as plt
import whisper

# -------------------------------
# Gemini API setup
# -------------------------------
genai.configure(api_key="AIzaSyAGXfs9WvTztnyltW-YRsQr77lGnBTlF2Y")  # ⚠️ Replace with os.getenv("GOOGLE_API_KEY") for safety

# -------------------------------
# Load job dataset (for roles)
# -------------------------------
@st.cache_data
def load_data():
    job_skills_df = pd.read_csv("data/job_skills_dataset_corrected.csv")
    return job_skills_df

job_skills_df = load_data()

# -------------------------------
# Record Audio
# -------------------------------
def record_audio(duration=30, fs=44100):
    st.info(" Recording... Please speak now...")
    recording = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype="int16")
    sd.wait()

    tmp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
    with wave.open(tmp_file.name, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(fs)
        wf.writeframes(recording.tobytes())
    return tmp_file.name

# -------------------------------
# Load Whisper model once
# -------------------------------
@st.cache_resource
def load_whisper_model():
    return whisper.load_model("base")

whisper_model = load_whisper_model()

# -------------------------------
# Streamlit UI
# -------------------------------
st.title(" Mock Interview Practice")

selected_role = st.selectbox(
    "Select a role for your interview:",
    sorted(job_skills_df["Job Title"].unique()),
)

# Define interview questions
interview_questions = [
    "Tell me about yourself.",
    f"Why are you interested in the role of {selected_role}?",
    "What are your strengths and weaknesses?",
    "Describe a challenge you faced and how you solved it.",
    "Where do you see yourself in 5 years?",
]

# Initialize session state
if "q_index" not in st.session_state:
    st.session_state.q_index = 0
if "feedback_list" not in st.session_state:
    st.session_state.feedback_list = []
if "answered" not in st.session_state:
    st.session_state.answered = False

# -------------------------------
# Interview Flow (One by One)
# -------------------------------
if st.session_state.q_index < len(interview_questions):
    current_q = interview_questions[st.session_state.q_index]
    st.subheader(f"🔹 Question {st.session_state.q_index+1}: {current_q}")

    # Step 1: Answer button
    if not st.session_state.answered:
        if st.button(" Answer this question"):
            audio_file = record_audio(duration=30)

            if audio_file:
                # Transcribe
                result = whisper_model.transcribe(audio_file)
                transcript = result["text"].strip()

                st.subheader("🗣️ Your Answer (Transcript)")
                st.write(transcript)

                # Gemini feedback
                feedback_prompt = f"""
                You are an AI interview coach. Evaluate the following candidate's answer to the question:
                {current_q}

                Candidate's answer:
                \"\"\"{transcript}\"\"\"

                Return results strictly in JSON with these fields:
                - clarity (0-10)
                - confidence (0-10)
                - technical_accuracy (0-10)
                - relevance (0-10)
                - suggestions
                """

                model = genai.GenerativeModel("gemini-2.0-flash")
                response = model.generate_content(feedback_prompt)

                try:
                    json_str = re.search(r"\{.*\}", response.text, re.S).group()
                    feedback = json.loads(json_str)

                    # Save question, answer & feedback
                    feedback["question"] = current_q
                    feedback["answer"] = transcript
                    st.session_state.feedback_list.append(feedback)

                    # Show feedback
                    st.subheader(" Interview Feedback Results")
                    st.metric(" Clarity", f"{feedback['clarity']}/10")
                    st.metric(" Confidence", f"{feedback['confidence']}/10")
                    st.metric(" Technical Accuracy", f"{feedback['technical_accuracy']}/10")
                    st.metric(" Relevance", f"{feedback['relevance']}/10")

                    st.subheader(" Suggestions")
                    st.write(feedback["suggestions"])

                    # Mark as answered
                    st.session_state.answered = True

                except Exception:
                    st.error(" Could not parse feedback. Raw response below:")
                    st.write(response.text)

    # Step 2: Next Question button
    if st.session_state.answered:
        if st.button(" Next Question"):
            st.session_state.q_index += 1
            st.session_state.answered = False
            st.experimental_rerun()

# -------------------------------
# Final Summary Dashboard
# -------------------------------
else:
    st.title(" Final Interview Dashboard")

    df = pd.DataFrame(st.session_state.feedback_list)

    # Reorder columns
    df = df[
        ["question", "answer", "clarity", "confidence", "technical_accuracy", "relevance", "suggestions"]
    ]

    st.subheader(" Detailed Feedback Per Question")
    st.dataframe(df, use_container_width=True)

    # Average scores
    avg_scores = df[["clarity", "confidence", "technical_accuracy", "relevance"]].mean()

    st.subheader(" Average Scores Across Interview")
    for key, val in avg_scores.items():
        st.metric(key.capitalize(), f"{val:.2f}/10")

    # Radar chart
    labels = list(avg_scores.keys())
    scores = avg_scores.tolist()
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    scores += scores[:1]
    angles += angles[:1]

    fig, ax = plt.subplots(figsize=(5, 5), subplot_kw=dict(polar=True))
    ax.plot(angles, scores, "o-", linewidth=2)
    ax.fill(angles, scores, alpha=0.25)
    ax.set_thetagrids(np.degrees(angles[:-1]), labels)
    ax.set_ylim(0, 10)
    st.pyplot(fig)

    # Overall suggestions
    st.subheader(" Overall Suggestions for Improvement")
    all_suggestions = [f["suggestions"] for f in st.session_state.feedback_list]
    st.write(" ".join(all_suggestions))
