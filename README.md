# Natural Language Processing Internship - Elevvo Pathways

This project is a part of my **Natural Language Processing Internship** at **Elevvo Pathways**, Egypt.

## Internship Details

- **Company:** Elevvo Pathways, Egypt
- **Internship Period:** July - August 2025

# Resume Screening System

An AI-powered resume screening system that matches resumes with job descriptions using NLP and semantic search.

- Datasets Sources:
- Resume.csv - [Kaggle](https://www.kaggle.com/datasets/snehaanbhawal/resume-dataset)
- job-descriptions - [huggingface](https://huggingface.co/datasets/jacob-hugging-face/job-descriptions)

- Test your resume/CV or try sample resumes

- Video Demo of app - https://youtu.be/8tCPVcwKb9U

Note: in the demo, I tested a free resume sample from: [Resume Samples](https://www.indeed.com/career-advice/resume-samples)

- Link to App Online - click the link in the About section on the left

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Resume-screen
   ```

2. **Create a virtual environment (recommended)**
   ```bash
   python -m venv resume_venv
   source resume_venv/bin/activate  # On Windows: .\resume_venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLTK data**
   ```python
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('wordnet')"
   ```

   ```python
   pip install nltk textblob
   ```

   ```python
   python -m textblob.download_corpora
   ```

## Running the Application

1. **Start the Streamlit app**
   ```bash
   streamlit run app.py
   ```

Note: It will take some time to run for the first time as it will download it's required packages

2. **Access the application**
   Open your web browser and navigate to:
   ```
   http://localhost:8501 or http://localhost:5000
   ```

## Project Structure

- `app.py` - Main Streamlit application
- `requirements.txt` - Python dependencies
- `dataset/` - Directory for resume and job description data
  - `Resume.csv` - Sample resume dataset (you need to add this)
- `utils/` - Utility modules
  - `file_processor.py` - Handles file uploads and processing
  - `text_processor.py` - Text preprocessing and feature extraction
  - `similarity_calculator.py` - Matching and ranking logic
  - `skill_extractor.py` - Skill extraction and matching

## Usage

1. Upload your resume (PDF, DOCX, or TXT)
2. The system will process your resume and match it against job descriptions
3. View your top job matches with similarity scores and skill matches

## Note

Make sure to place your resume dataset in the `dataset/` directory before running the application. The expected file is `dataset/Resume.csv`.
