# Aneurysm Detection System

A web-based application for detecting and analyzing brain aneurysms using medical imaging data, built with FastAPI and Streamlit.

## ✨ Features

- **DICOM/NIfTI Image Processing**: Support for medical imaging formats
- **Aneurysm Detection**: Integration with deep learning models
- **Interactive Visualization**: 2D/3D visualization of results
- **User-friendly Interface**: Intuitive web interface for medical professionals
- **Secure File Upload**: Safe handling of medical imaging data
- **Detailed Reporting**: Comprehensive analysis and exportable reports

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip (Python package manager)
- Git (for cloning the repository)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/aneurysm-detection.git
   cd aneurysm-detection/aneurysm_detection_app
   ```

2. **Set up a virtual environment**
   ```bash
   # Create a virtual environment
   python -m venv venv
   
   # Activate the virtual environment
   # On macOS/Linux:
   source venv/bin/activate
   # On Windows:
   # venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## 🖥️ Running the Application

### Start the FastAPI Backend

In the project root directory, run:

```bash
# Navigate to the app directory
cd app

# Start the FastAPI server with auto-reload
uvicorn main:app --reload
```

The backend server will start at `http://localhost:8000`

### Access the Web Interface

Open your web browser and navigate to:
- Main application: `http://localhost:8000`
- Interactive API documentation: `http://localhost:8000/docs`
- Alternative API documentation: `http://localhost:8000/redoc`

## 🧪 Testing with Sample Data

To test the application with sample DICOM data:

1. Create an `uploads` directory in the `app` folder if it doesn't exist
2. Place your DICOM files in the `app/uploads` directory
3. Use the web interface to upload and process the files

## 🏗️ Project Structure

```
aneurysm_detection_app/
├── app/
│   ├── api/               # API endpoints and routes
│   ├── core/              # Core application logic
│   ├── models/            # ML models and inference
│   ├── static/            # Static files (CSS, JS, images)
│   │   ├── css/           # Custom styles
│   │   └── js/            # JavaScript files
│   ├── templates/         # HTML templates
│   │   ├── base.html      # Base template
│   │   ├── index.html     # Home page
│   │   ├── upload.html    # File upload page
│   │   ├── results.html   # Results page
│   │   └── about.html     # About page
│   ├── uploads/           # Uploaded DICOM files
│   ├── results/           # Processing results
│   ├── main.py           # FastAPI application
│   └── streamlit_app.py  # Streamlit frontend (optional)
├── tests/                # Test files
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

## 🔧 API Endpoints

- `GET /`: Home page
- `GET /upload`: File upload interface
- `POST /api/upload`: Handle file uploads
- `GET /results`: View latest results
- `GET /results/{scan_id}`: View specific scan results
- `GET /about`: About page
- `GET /health`: Health check endpoint

## 🐳 Docker Support (Optional)

To run the application using Docker:

```bash
# Build the Docker image
docker build -t aneurysm-detection .

# Run the container
docker run -d --name aneurysm-app -p 8000:8000 aneurysm-detection
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📬 Contact

For support or questions, please contact:
- Email: support@aneurysmdetect.com
- GitHub Issues: [https://github.com/yourusername/aneurysm-detection/issues](https://github.com/yourusername/aneurysm-detection/issues)

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 🙏 Acknowledgments

- [FastAPI](https://fastapi.tiangolo.com/) - The web framework used
- [Streamlit](https://streamlit.io/) - For the interactive frontend
- [Pydicom](https://pydicom.github.io/) - For DICOM file handling
- [Nibabel](https://nipy.org/nibabel/) - For NIfTI file support
