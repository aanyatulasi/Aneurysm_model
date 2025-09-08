from fastapi import FastAPI, Request, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from pathlib import Path
import uvicorn
import os
import shutil
from typing import List, Optional
import json
from datetime import datetime

# Initialize FastAPI app
app = FastAPI(
    title="Aneurysm Detection API",
    description="API for detecting aneurysms in medical imaging data",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base directory
BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
RESULTS_DIR = BASE_DIR / "results"

# Create necessary directories
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(RESULTS_DIR, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Setup templates
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

# In-memory storage for demo purposes (in production, use a database)
scans_db = {}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.get("/upload", response_class=HTMLResponse)
async def upload_page(request: Request):
    return templates.TemplateResponse("upload.html", {"request": request})

@app.post("/api/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    """Handle file uploads"""
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    scan_id = f"scan_{int(datetime.now().timestamp())}"
    scan_dir = UPLOAD_DIR / scan_id
    os.makedirs(scan_dir, exist_ok=True)
    
    saved_files = []
    for file in files:
        file_path = scan_dir / file.filename
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        saved_files.append(str(file_path.relative_to(UPLOAD_DIR)))
    
    # In a real app, you would process the files here
    # For now, we'll just store the metadata
    scans_db[scan_id] = {
        "id": scan_id,
        "status": "uploaded",
        "files": saved_files,
        "created_at": datetime.now().isoformat(),
        "results": None
    }
    
    return {"scan_id": scan_id, "status": "uploaded", "file_count": len(saved_files)}

@app.get("/results/{scan_id}", response_class=HTMLResponse)
async def view_results(request: Request, scan_id: str):
    """View results for a specific scan"""
    if scan_id not in scans_db:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    # In a real app, you would load the actual results here
    # For now, we'll use sample data
    sample_results = {
        "aneurysms": [
            {
                "id": 1,
                "location": "MCA Bifurcation",
                "size": "5.2 x 4.8 mm",
                "confidence": 96.7,
                "status": "Needs Review"
            },
            {
                "id": 2,
                "location": "ACA",
                "size": "3.1 x 2.9 mm",
                "confidence": 92.1,
                "status": "Needs Review"
            },
            {
                "id": 3,
                "location": "Basilar Tip",
                "size": "7.5 x 6.8 mm",
                "confidence": 87.3,
                "status": "Critical"
            }
        ],
        "summary": {
            "total_aneurysms": 3,
            "confidence": 94.5,
            "processing_time": 2.3,
            "scan_type": "DICOM"
        }
    }
    
    scans_db[scan_id]["results"] = sample_results
    scans_db[scan_id]["status"] = "processed"
    
    return templates.TemplateResponse("results.html", {
        "request": request,
        "scan": scans_db[scan_id],
        "results": sample_results
    })

@app.get("/results", response_class=HTMLResponse)
async def results_page(request: Request):
    """Show the latest results or redirect to upload"""
    if not scans_db:
        return RedirectResponse(url="/upload")
    
    latest_scan = max(scans_db.values(), key=lambda x: x["created_at"])
    return RedirectResponse(url=f"/results/{latest_scan['id']}")

@app.get("/about", response_class=HTMLResponse)
async def about_page(request: Request):
    """Show the about page"""
    return templates.TemplateResponse("about.html", {"request": request})

@app.get("/api/scans/{scan_id}")
async def get_scan(scan_id: str):
    """Get scan details by ID"""
    if scan_id not in scans_db:
        raise HTTPException(status_code=404, detail="Scan not found")
    return scans_db[scan_id]

@app.get("/health")
async def health_check():
    return {"status": "healthy", "version": "1.0.0"}

# Error handlers
@app.exception_handler(404)
async def not_found_exception_handler(request: Request, exc: HTTPException):
    return templates.TemplateResponse("404.html", {"request": request}, status_code=404)

@app.exception_handler(500)
async def server_error_exception_handler(request: Request, exc: HTTPException):
    return templates.TemplateResponse("500.html", {"request": request}, status_code=500)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
