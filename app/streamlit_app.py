import streamlit as st
import requests
import os
from pathlib import Path
import base64
import io
from PIL import Image
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Aneurysm Detection System",
    page_icon="🩺",
    layout="wide"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main {
        padding: 2rem;
    }
    .header {
        color: #2c3e50;
        margin-bottom: 2rem;
    }
    .upload-section {
        background-color: #f8f9fa;
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .results-section {
        margin-top: 2rem;
    }
</style>
""", unsafe_allow_html=True)

def main():
    st.title("Aneurysm Detection System")
    st.markdown("---")
    
    # Sidebar for navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio("Go to", ["Home", "Upload Scans", "Results", "About"])
    
    if page == "Home":
        show_home()
    elif page == "Upload Scans":
        show_upload()
    elif page == "Results":
        show_results()
    else:
        show_about()

def show_home():
    st.header("Welcome to Aneurysm Detection System")
    st.write("""
    This application helps in detecting brain aneurysms from medical imaging data.
    
    ### Features:
    - Upload DICOM or NIfTI scans
    - Automatic aneurysm detection
    - 3D visualization of results
    - Detailed analysis reports
    
    ### Getting Started:
    1. Go to 'Upload Scans' to upload your medical images
    2. View results in the 'Results' section
    """)

# API configuration
API_BASE_URL = "http://localhost:8000"

def upload_files_to_backend(files):
    """Helper function to upload files to the FastAPI backend"""
    try:
        # Create a list of file tuples for the request
        file_list = [("files", (file.name, file.getvalue(), file.type)) 
                    for file in files]
        
        # Make the request to the FastAPI backend
        response = requests.post(
            f"{API_BASE_URL}/api/upload",
            files=file_list
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error uploading files: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            st.error(f"Response: {e.response.text}")
        return None

def show_upload():
    st.header("Upload Medical Scans")
    
    with st.container():
        st.subheader("Upload DICOM/NIfTI Files")
        uploaded_files = st.file_uploader(
            "Choose DICOM or NIfTI files",
            type=['dcm', 'nii', 'nii.gz'],
            accept_multiple_files=True,
            key="file_uploader"
        )
        
        if uploaded_files:
            st.success(f"{len(uploaded_files)} file(s) ready for upload!")
            
            # Process button
            if st.button("Upload & Process Scans", key="process_button"):
                with st.spinner("Uploading and processing scans... This may take a few minutes."):
                    # Upload files to the FastAPI backend
                    result = upload_files_to_backend(uploaded_files)
                    
                    if result:
                        st.session_state['processing_complete'] = True
                        st.session_state['scan_id'] = result.get('scan_id')
                        st.session_state['upload_status'] = result.get('status')
                        st.session_state['file_count'] = result.get('file_count', 0)
                        
                        st.success("✅ Files uploaded and processing started!")
                        st.experimental_rerun()
                    else:
                        st.error("Failed to upload files. Please try again.")

def get_scan_results(scan_id):
    """Helper function to fetch scan results from the FastAPI backend"""
    try:
        response = requests.get(f"{API_BASE_URL}/api/scans/{scan_id}")
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Error fetching scan results: {str(e)}")
        if hasattr(e, 'response') and e.response is not None:
            st.error(f"Response: {e.response.text}")
        return None

def show_results():
    st.header("Analysis Results")
    
    # Check if we have a scan ID in the session state
    if 'scan_id' not in st.session_state:
        st.info("No scan data available. Please upload and process scans first.")
        return
    
    # Show loading state while fetching results
    with st.spinner("Fetching scan results..."):
        scan_data = get_scan_results(st.session_state['scan_id'])
    
    if not scan_data:
        st.error("Failed to load scan results. Please try again.")
        return
    
    # Display scan information
    st.subheader(f"Scan ID: {scan_data.get('id', 'N/A')}")
    
    # Show status
    status = scan_data.get('status', 'unknown').capitalize()
    status_emoji = "✅" if status.lower() == 'processed' else "⏳"
    st.write(f"**Status:** {status_emoji} {status}")
    
    # Show basic scan info
    if 'created_at' in scan_data:
        st.write(f"**Uploaded on:** {scan_data['created_at']}")
    if 'file_count' in scan_data:
        st.write(f"**Files uploaded:** {scan_data['file_count']}")
    
    # Show results if available
    if scan_data.get('results'):
        results = scan_data['results']
        
        # Create columns for image display
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Original Scan")
            # In a real app, you would display the actual DICOM image here
            st.image("https://via.placeholder.com/400x400?text=Original+Scan", 
                    caption="Original Scan (Placeholder)", use_column_width=True)
        
        with col2:
            st.subheader("Detected Aneurysms")
            # In a real app, you would display the processed image with detections
            st.image("https://via.placeholder.com/400x400?text=Detected+Aneurysms", 
                    caption="Detected Aneurysms (Placeholder)", use_column_width=True)
        
        # Show detailed results if available
        if 'aneurysms' in results and results['aneurysms']:
            st.subheader("Detected Aneurysms")
            for i, aneurysm in enumerate(results['aneurysms'], 1):
                with st.expander(f"Aneurysm {i}: {aneurysm.get('location', 'Unknown')}"):
                    st.write(f"**Size:** {aneurysm.get('size', 'N/A')}")
                    st.write(f"**Confidence:** {aneurysm.get('confidence', 'N/A')}%")
                    st.write(f"**Status:** {aneurysm.get('status', 'N/A')}")
        
        # Show summary
        if 'summary' in results:
            st.subheader("Analysis Summary")
            summary = results['summary']
            st.write(f"**Total Aneurysms Detected:** {summary.get('total_aneurysms', 0)}")
            st.write(f"**Overall Confidence:** {summary.get('confidence', 'N/A')}%")
            st.write(f"**Processing Time:** {summary.get('processing_time', 'N/A')}s")
            
            # Show any additional notes
            if 'notes' in summary and summary['notes']:
                st.subheader("Notes")
                st.info(summary['notes'])
    else:
        st.info("Scan processing is not yet complete. Please check back later.")
        st.info("This page will automatically refresh when results are available.")
        
        # Add a refresh button
        if st.button("🔄 Refresh Results"):
            st.experimental_rerun()

def show_about():
    st.header("About")
    st.write("""
    ### Aneurysm Detection System
    Version: 1.0.0
    
    This application is designed to assist medical professionals in detecting
    brain aneurysms from medical imaging data using advanced deep learning models.
    
    For support or to report issues, please contact:
    support@aneurysmdetect.com
    """)

if __name__ == "__main__":
    main()
