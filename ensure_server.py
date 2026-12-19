import socket
import subprocess
import time
import os

def ensure_server():
    s = socket.socket()
    try:
        s.connect(('127.0.0.1', 8000))
        s.close()
        return None
    except:
        s.close()
    
    python_exe = os.path.abspath('.venv/Scripts/python.exe')
    if not os.path.exists(python_exe):
        python_exe = 'python'
    
    proc = subprocess.Popen([python_exe, '-m', 'uvicorn', 'main:app', '--port', '8000'],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    # wait for port 8000
    for _ in range(20):
        time.sleep(0.5)
        s = socket.socket()
        try:
            s.connect(('127.0.0.1', 8000))
            s.close()
            print("Server started successfully.")
            return proc
        except:
            s.close()
    raise RuntimeError("Failed to start server on port 8000")

if __name__ == '__main__':
    ensure_server()
