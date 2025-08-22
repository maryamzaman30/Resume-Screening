import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from typing import List, Dict
import streamlit as st

def calculate_similarities(resume_embedding: np.ndarray, job_embeddings: np.ndarray) -> np.ndarray:
    """
    Calculate cosine similarities between resume and job embeddings
    
    Args:
        resume_embedding: Resume embedding vector
        job_embeddings: Array of job description embeddings
    
    Returns:
        np.ndarray: Array of similarity scores
    """
    try:
        # Calculate cosine similarity
        similarities = cosine_similarity(resume_embedding, job_embeddings)[0]
        return similarities
    except Exception as e:
        st.error(f"Error calculating similarities: {str(e)}")
        return np.array([])

def find_top_matches(similarities: np.ndarray, job_data: List[Dict], top_k: int = 10) -> List[Dict]:
    """
    Find top k matching jobs based on similarity scores
    
    Args:
        similarities: Array of similarity scores
        job_data: List of job dictionaries
        top_k: Number of top matches to return
    
    Returns:
        List[Dict]: List of top matching jobs with similarity scores
    """
    try:
        if len(similarities) == 0:
            return []
        
        # Get top k indices
        top_indices = np.argsort(similarities)[::-1][:top_k]
        
        # Create result list
        matches = []
        for idx in top_indices:
            job = job_data[idx].copy()
            job['similarity'] = float(similarities[idx])  # Convert numpy float to Python float
            job['rank'] = len(matches) + 1
            matches.append(job)
        
        return matches
    except Exception as e:
        st.error(f"Error finding top matches: {str(e)}")
        return []

