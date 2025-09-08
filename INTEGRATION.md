# Frontend-Backend Integration Guide

This document explains how the Streamlit frontend and FastAPI backend interact in the Aneurysm Detection System.

## Architecture Overview

```
┌─────────────────────┐     ┌─────────────────────┐     ┌─────────────────────┐
│                   │     │                   │     │                   │
│  Streamlit        │     │  FastAPI         │     │  Data Storage     │
│  Frontend         │◄───►│  Backend         │◄───►│  (DICOM files,    │
│  (port 8501)      │     │  (port 8000)     │     │   results)        │
│                   │     │                   │     │                   │
└───────────────────┘     └───────────────────┘     └───────────────────┘
```

## API Endpoints

### 1. File Upload

- **Endpoint**: `POST /api/upload`
- **Content-Type**: `multipart/form-data`
- **Parameters**: 
  - `files`: List of DICOM files to upload
- **Response**:
  ```json
  {
    "scan_id": "scan_1234567890",
    "status": "uploaded",
    "file_count": 1
  }
  ```

### 2. Get Scan Details

- **Endpoint**: `GET /api/scans/{scan_id}`
- **Response**:
  ```json
  {
    "id": "scan_1234567890",
    "status": "processing|completed|error",
    "files": ["path/to/file1.dcm"],
    "created_at": "2025-09-07T12:34:56.789012",
    "results": {
      "aneurysms": [
        {
          "id": 1,
          "location": "MCA Bifurcation",
          "size": "5.2 x 4.8 mm",
          "confidence": 96.7,
          "status": "Needs Review"
        }
      ]
    }
  }
  ```

## Data Flow

1. **File Upload**
   - User uploads DICOM files through the Streamlit interface
   - Streamlit sends files to FastAPI's `/api/upload` endpoint
   - FastAPI saves files to the uploads directory
   - FastAPI returns a scan ID for tracking

2. **Processing**
   - Backend processes the DICOM files (in a real implementation)
   - Results are stored with the scan ID

3. **Results Retrieval**
   - Frontend polls `/api/scans/{scan_id}` for updates
   - Results are displayed when processing is complete

## Error Handling

- **400 Bad Request**: Invalid file format or missing files
- **404 Not Found**: Scan ID not found
- **500 Internal Server Error**: Server-side processing error

## Development Notes

- The frontend and backend run as separate services
- CORS is enabled on the FastAPI backend to allow cross-origin requests
- File paths are relative to the backend's working directory
- In-memory storage is used for demonstration (replace with a database in production)

## Testing the Integration

1. Start the FastAPI backend:
   ```bash
   cd app
   uvicorn main:app --reload
   ```

2. In a new terminal, start the Streamlit frontend:
   ```bash
   cd app
   streamlit run streamlit_app.py
   ```

3. Use the test script to verify the API:
   ```bash
   python test_upload.py
   ```

## Security Considerations

- Add authentication for production use
- Validate all user inputs on both client and server
- Implement rate limiting
- Use HTTPS in production
- Sanitize file names to prevent directory traversal attacks
