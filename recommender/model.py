import numpy as np
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors

def train_models(skills_scaled, n_clusters=11):
    """Train clustering (KMeans) and similarity (KNN) models."""
    # KMeans clustering
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    clusters = kmeans.fit_predict(skills_scaled)

    # KNN model
    knn_model = NearestNeighbors(n_neighbors=5, algorithm='auto')
    knn_model.fit(skills_scaled)

    return kmeans, knn_model, clusters

def recommend_jobs(knn_model, user_skills_scaled, jobs_encoded_df):
    """Find closest jobs to user skills."""
    distances, indices = knn_model.kneighbors(user_skills_scaled)
    recommendations = []
    for idx in indices[0]:
        job = jobs_encoded_df.iloc[idx]
        recommendations.append(
            f"- {job['Job Title']} at {job['Company']} ( {job['Salary']})"
        )
    return recommendations

def suggest_clusters(kmeans, user_skills_scaled, jobs_encoded_df):
    """Suggest related job fields and titles based on clustering."""
    user_cluster = kmeans.predict(user_skills_scaled)[0]
    similar_jobs = jobs_encoded_df[jobs_encoded_df['Cluster'] == user_cluster]

    top_fields = similar_jobs['Job Category'].value_counts().head(3).index.tolist()
    top_titles = similar_jobs['Job Title'].value_counts().head(5).index.tolist()

    return top_fields, top_titles
