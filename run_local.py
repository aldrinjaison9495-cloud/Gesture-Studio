import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py",
                    "--server.address=127.0.0.1"], cwd=Path(__file__).parent,
                   env=dict(os.environ, GESTURE_LOCAL="1"), check=True)
