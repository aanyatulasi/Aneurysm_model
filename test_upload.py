import os
import requests
from verify_dicom import verify_dicom

def test_upload(api_url, file_path):
    """
    Test file upload to the FastAPI application.
    """
    # Verify the DICOM file first
    if not verify_dicom(file_path):
        print("❌ DICOM file verification failed. Aborting upload test.")
        return False
    
    # Prepare the file for upload
    with open(file_path, 'rb') as f:
        files = [('files', (os.path.basename(file_path), f, 'application/dicom'))]
        
        try:
            # Send POST request to upload endpoint
            print(f"\n📤 Uploading {file_path} to {api_url}...")
            response = requests.post(f"{api_url}/api/upload", files=files)
            
            # Check response status
            if response.status_code == 200:
                result = response.json()
                print("✅ Upload successful!")
                print(f"   - Scan ID: {result.get('scan_id')}")
                print(f"   - Status: {result.get('status')}")
                print(f"   - File Count: {result.get('file_count')}")
                return result
            else:
                print(f"❌ Upload failed with status code {response.status_code}")
                print(f"   - Error: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"❌ Error making request: {e}")
            return False

def test_scan_retrieval(api_url, scan_id):
    """
    Test retrieving scan information from the API.
    """
    try:
        print(f"\n🔍 Retrieving scan with ID: {scan_id}")
        response = requests.get(f"{api_url}/api/scans/{scan_id}")
        
        if response.status_code == 200:
            scan_data = response.json()
            print("✅ Scan retrieval successful!")
            print("   - Scan details:")
            for key, value in scan_data.items():
                print(f"     - {key}: {value}")
            return True
        else:
            print(f"❌ Failed to retrieve scan: {response.status_code}")
            print(f"   - Error: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Error retrieving scan: {e}")
        return False

if __name__ == "__main__":
    # API base URL (update if your server is running on a different address/port)
    API_URL = "http://localhost:8000"
    
    # Path to the sample DICOM file
    sample_file = os.path.join("samples", "sample_aneurysm.dcm")
    
    # Test 1: Upload the sample DICOM file
    upload_result = test_upload(API_URL, sample_file)
    if upload_result and isinstance(upload_result, dict) and 'scan_id' in upload_result:
        # Use the scan_id from the upload response
        test_scan_id = upload_result['scan_id']
        
        # Test 2: Retrieve the scan information
        test_scan_retrieval(API_URL, test_scan_id)
