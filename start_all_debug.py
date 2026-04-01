import subprocess
import time
import sys
import os

def start_servers():
    print("🐾 Starting PawMedic Dual Server System...")
    
    # Use log files to capture output
    with open("disease_api.log", "w") as d_log, open("main_backend.log", "w") as m_log:
        
        # 1. Start PetDiseaseApi (FastAPI) on port 10000
        print("🚀 Starting PetDiseaseApi (YOLOv8) on port 10000...")
        disease_api_dir = os.path.join(os.getcwd(), "PetDiseaseApi")
        disease_process = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "10000"],
            cwd=disease_api_dir,
            stdout=d_log,
            stderr=d_log
        )
        
        # Wait a bit for FastAPI to start
        time.sleep(3)
        
        # 2. Start Main Backend (Flask) on port 5000
        print("🔥 Starting Main Backend (Flask) on port 5000...")
        flask_process = subprocess.Popen(
            [sys.executable, "app.py"],
            cwd=os.getcwd(),
            stdout=m_log,
            stderr=m_log
        )
        
        try:
            while True:
                time.sleep(2)
                if disease_process.poll() is not None:
                    print("❌ PetDiseaseApi stopped unexpectedly. Check disease_api.log")
                    break
                if flask_process.poll() is not None:
                    print("❌ Main Backend stopped unexpectedly. Check main_backend.log")
                    break
        except KeyboardInterrupt:
            print("\n🛑 Stopping servers...")
            disease_process.terminate()
            flask_process.terminate()
            print("✅ Servers stopped.")

if __name__ == "__main__":
    start_servers()
