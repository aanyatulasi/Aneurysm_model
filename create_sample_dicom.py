import os
import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileDataset, FileMetaDataset
from pydicom.uid import UID, ImplicitVRLittleEndian
from datetime import datetime

def create_sample_dicom(output_dir, filename="sample.dcm"):
    """
    Create a sample DICOM file for testing purposes.
    """
    # Create directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)
    
    # File path
    file_path = os.path.join(output_dir, filename)
    
    # Create the file meta data
    file_meta = FileMetaDataset()
    file_meta.MediaStorageSOPClassUID = UID("1.2.840.10008.5.1.4.1.1.2")  # CT Image Storage
    file_meta.MediaStorageSOPInstanceUID = pydicom.uid.generate_uid()
    file_meta.ImplementationClassUID = pydicom.uid.generate_uid()
    file_meta.TransferSyntaxUID = ImplicitVRLittleEndian
    
    # Create a new DICOM dataset with file meta
    ds = Dataset()
    ds.file_meta = file_meta
    
    # Set the transfer syntax
    ds.is_little_endian = True
    ds.is_implicit_VR = True
    
    # Add required DICOM fields
    ds.PatientName = "Test^Patient"
    ds.PatientID = "12345"
    ds.PatientBirthDate = "20000101"
    ds.PatientSex = "O"  # Other
    ds.StudyDate = datetime.now().strftime("%Y%m%d")
    ds.StudyTime = datetime.now().strftime("%H%M%S")
    ds.StudyInstanceUID = pydicom.uid.generate_uid()
    ds.SeriesInstanceUID = pydicom.uid.generate_uid()
    ds.SOPInstanceUID = file_meta.MediaStorageSOPInstanceUID
    ds.SOPClassUID = file_meta.MediaStorageSOPClassUID
    ds.Modality = "CT"
    
    # Image parameters
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.Rows = 256
    ds.Columns = 256
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 1
    ds.WindowCenter = 40
    ds.WindowWidth = 400
    
    # Create a simple gradient image
    arr = np.zeros((ds.Rows, ds.Columns), dtype=np.uint16)
    for i in range(ds.Rows):
        for j in range(ds.Columns):
            arr[i, j] = i + j
    
    # Set the pixel data
    ds.PixelData = arr.tobytes()
    
    # Set the transfer syntax for the dataset
    ds.file_meta.TransferSyntaxUID = pydicom.uid.ExplicitVRLittleEndian
    ds.is_implicit_VR = False
    ds.is_little_endian = True
    
    # Save the file with DICOM preamble and file meta information
    pydicom.dcmwrite(file_path, ds, write_like_original=False)
    
    print(f"Sample DICOM file created at: {file_path}")
    return file_path

if __name__ == "__main__":
    # Create a samples directory
    samples_dir = os.path.join(os.path.dirname(__file__), "samples")
    os.makedirs(samples_dir, exist_ok=True)
    
    # Create a sample DICOM file
    create_sample_dicom(samples_dir, "sample_aneurysm.dcm")
