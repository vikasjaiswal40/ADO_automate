#!/usr/bin/env python3
"""
Startup script for PBI Creation Tool
This script starts both the FastAPI backend and Streamlit frontend
"""

import os
import sys
import subprocess
import time
import signal
import threading
from pathlib import Path

def run_backend():
    """Run the FastAPI backend"""
    print("🚀 Starting FastAPI backend...")
    os.chdir(Path(__file__).parent / "backend")

    try:
        subprocess.run([
            sys.executable, "main.py"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Backend failed with error: {e}")
    except KeyboardInterrupt:
        print("🛑 Backend stopped by user")

def run_frontend():
    """Run the Streamlit frontend"""
    print("🎨 Starting Streamlit frontend...")
    os.chdir(Path(__file__).parent / "frontend")

    # Wait a bit for backend to start
    time.sleep(3)

    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "streamlit_app.py",
            "--server.port", "8501",
            "--server.address", "localhost"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Frontend failed with error: {e}")
    except KeyboardInterrupt:
        print("🛑 Frontend stopped by user")

def main():
    """Main function to start both services"""
    print("🌟 Starting PBI Creation Tool...")
    print("📋 FastAPI Backend: http://localhost:8000")
    print("🎨 Streamlit Frontend: http://localhost:8501")
    print("\n📍 Press Ctrl+C to stop both services\n")

    # Create threads for both services
    backend_thread = threading.Thread(target=run_backend, daemon=True)
    frontend_thread = threading.Thread(target=run_frontend, daemon=True)

    try:
        # Start both services
        backend_thread.start()
        frontend_thread.start()

        # Wait for both threads
        while backend_thread.is_alive() or frontend_thread.is_alive():
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 Shutting down services...")
        # The daemon threads will be terminated when main thread exits

    print("✅ All services stopped")

if __name__ == "__main__":
    main()