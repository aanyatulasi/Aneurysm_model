import os
import pydicom
import numpy as np
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import UID

def verify_dicom(file_path):
    """
    Verify that a DICOM file is valid and display basic information.
    """
    try:
        # Read the DICOM file with force=True to handle missing DICOM header
        ds = pydicom.dcmread(file_path, force=True)
        
        print("✅ DICOM file is valid!")
        print("\nBasic Information:")
        print(f"Patient Name: {getattr(ds, 'PatientName', 'N/A')}")
        print(f"Patient ID: {getattr(ds, 'PatientID', 'N/A')}")
        print(f"Modality: {getattr(ds, 'Modality', 'N/A')}")
        print(f"Study Date: {getattr(ds, 'StudyDate', 'N/A')}")
        print(f"Image Size: {getattr(ds, 'Rows', 'N/A')}x{getattr(ds, 'Columns', 'N/A')}")
        
        # Check if pixel data exists
        if hasattr(ds, 'pixel_array'):
            pixel_array = ds.pixel_array
            print(f"\nPixel Data:")
            print(f"  - Shape: {pixel_array.shape}")
            print(f"  - Data Type: {pixel_array.dtype}")
            print(f"  - Min Value: {np.min(pixel_array)}")
            print(f"  - Max Value: {np.max(pixel_array)}")
            print(f"  - Mean Value: {np.mean(pixel_array):.2f}")
        else:
            print("\nNo pixel data found in DICOM file.")
            
        return True
        
    except Exception as e:
        print(f"❌ Error reading DICOM file: {str(e)}")
        return False

if __name__ == "__main__":
    # Path to the sample DICOM file
    sample_file = os.path.join("samples", "sample_aneurysm.dcm")
    
    if os.path.exists(sample_file):
        print(f"Verifying DICOM file: {sample_file}")
        verify_dicom(sample_file)
    else:
        print(f"Error: File not found: {sample_file}")
        print("Please run create_sample_dicom.py first to generate a sample DICOM file.")
