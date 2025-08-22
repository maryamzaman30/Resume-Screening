import streamlit as st
import PyPDF2
import docx
import io
from typing import Optional

def process_uploaded_file(uploaded_file) -> Optional[str]:
    """
    Process uploaded file and extract text content
    
    Args:
        uploaded_file: Streamlit uploaded file object
    
    Returns:
        str: Extracted text content or None if failed
    """
    try:
        file_extension = uploaded_file.name.split('.')[-1].lower()
        
        if file_extension == 'txt':
            # Process text file
            return process_txt_file(uploaded_file)
        elif file_extension == 'pdf':
            # Process PDF file
            return process_pdf_file(uploaded_file)
        elif file_extension == 'docx':
            # Process DOCX file
            return process_docx_file(uploaded_file)
        else:
            st.error(f"Unsupported file format: {file_extension}")
            return None
            
    except Exception as e:
        st.error(f"Error processing file: {str(e)}")
        return None

def process_txt_file(uploaded_file) -> Optional[str]:
    """Process text file and extract content"""
    try:
        # Read text file
        stringio = io.StringIO(uploaded_file.getvalue().decode("utf-8"))
        text = stringio.read()
        return text.strip()
    except Exception as e:
        st.error(f"Error reading text file: {str(e)}")
        return None

def process_pdf_file(uploaded_file) -> Optional[str]:
    """Process PDF file and extract text content"""
    try:
        # Create PDF reader object
        pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.getvalue()))
        
        text = ""
        # Extract text from all pages
        for page in pdf_reader.pages:
            try:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
            except Exception as page_error:
                st.warning(f"Could not extract text from one page: {str(page_error)}")
                continue
        
        if not text.strip():
            st.error("No text could be extracted from the PDF file.")
            return None
            
        return text.strip()
    except Exception as e:
        st.error(f"Error reading PDF file: {str(e)}")
        return None

def process_docx_file(uploaded_file) -> Optional[str]:
    """Process DOCX file and extract text content"""
    try:
        # Read DOCX file
        doc = docx.Document(io.BytesIO(uploaded_file.getvalue()))
        
        text = ""
        # Extract text from all paragraphs
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        
        # Extract text from tables if any
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        text += cell.text + " "
                text += "\n"
        
        if not text.strip():
            st.error("No text could be extracted from the DOCX file.")
            return None
            
        return text.strip()
    except Exception as e:
        st.error(f"Error reading DOCX file: {str(e)}")
        return None

def validate_file_size(uploaded_file, max_size_mb: int = 10) -> bool:
    """
    Validate uploaded file size
    
    Args:
        uploaded_file: Streamlit uploaded file object
        max_size_mb: Maximum file size in MB
    
    Returns:
        bool: True if file size is valid, False otherwise
    """
    try:
        file_size = len(uploaded_file.getvalue())
        max_size_bytes = max_size_mb * 1024 * 1024
        
        if file_size > max_size_bytes:
            st.error(f"File size ({file_size / 1024 / 1024:.1f} MB) exceeds maximum limit of {max_size_mb} MB")
            return False
        
        return True
    except Exception as e:
        st.error(f"Error validating file size: {str(e)}")
        return False
