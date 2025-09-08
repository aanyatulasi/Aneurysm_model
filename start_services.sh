#!/bin/bash

# Start the FastAPI backend in the background
echo "🚀 Starting FastAPI backend on port 8000..."
cd app
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Give the backend a moment to start
sleep 2

# Start the Streamlit frontend in the background
echo "🚀 Starting Streamlit frontend on port 8501..."
streamlit run streamlit_app.py &
FRONTEND_PID=$!

# Function to clean up processes on script exit
cleanup() {
    echo "🛑 Stopping services..."
    kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
    exit 0
}

# Set up trap to catch script termination
trap cleanup INT TERM

# Keep the script running
wait $BACKEND_PID $FRONTEND_PID
