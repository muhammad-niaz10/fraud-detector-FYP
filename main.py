import subprocess
import time
import sys
import os

def main():
    print("Starting FastAPI backend...")
    # Start the backend on port 8000
    backend = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
    )
    
    # Wait to ensure the backend is up before the frontend starts
    time.sleep(3)
    
    print("Starting Streamlit frontend...")
    # Optional: pass the API_URL to streamlit
    env = os.environ.copy()
    env["API_URL"] = "http://127.0.0.1:8000"
    
    # Start the frontend on port 7860 (default for Hugging Face Docker Spaces)
    frontend = subprocess.Popen(
        [sys.executable, "-m", "streamlit", "run", "frontend.py", "--server.port", "7860", "--server.address", "0.0.0.0"],
        env=env
    )
    
    try:
        backend.wait()
        frontend.wait()
    except KeyboardInterrupt:
        print("Shutting down processes...")
        backend.terminate()
        frontend.terminate()

if __name__ == "__main__":
    main()
