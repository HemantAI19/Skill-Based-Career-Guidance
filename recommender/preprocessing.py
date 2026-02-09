import pandas as pd
import numpy as np
from sklearn.preprocessing import MultiLabelBinarizer, StandardScaler, LabelEncoder
import os

DATA_PATH = "data"

def load_data():
    """Load job skills and learning resources datasets."""
    job_skills_df = pd.read_csv(os.path.join(DATA_PATH, "job_skills_dataset_corrected.csv"))
    learning_resources_df = pd.read_csv(os.path.join(DATA_PATH, "learning_resources_dataset.csv"))
    return job_skills_df, learning_resources_df

def preprocess_jobs(job_skills_df):
    """Preprocess job dataset: encode skills, scale features, label encode categories."""
    
    # Clean skill strings
    job_skills_df['Skills Required'] = job_skills_df['Skills Required'].str.replace(' ', '')
    job_skills_df['Skill_List'] = job_skills_df['Skills Required'].str.split(',')

    # Multi-hot encode skills
    mlb = MultiLabelBinarizer()
    skills_encoded = pd.DataFrame(
        mlb.fit_transform(job_skills_df['Skill_List']),
        columns=mlb.classes_
    )

    # Combine features
    jobs_encoded_df = pd.concat(
        [job_skills_df[['Job Title', 'Job Category', 'Company', 'Salary']], skills_encoded],
        axis=1
    )

    # Encode job categories
    le = LabelEncoder()
    jobs_encoded_df['Job Category Encoded'] = le.fit_transform(jobs_encoded_df['Job Category'])

    # Scale skill features
    skill_features = skills_encoded.columns
    scaler = StandardScaler()
    skills_scaled = scaler.fit_transform(jobs_encoded_df[skill_features])

    return jobs_encoded_df, skills_encoded, skill_features, scaler
