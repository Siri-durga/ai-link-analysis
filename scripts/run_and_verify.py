from __future__ import annotations

import os
import subprocess
import sys
import time

def main():
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    python_exe = sys.executable

    print(f"Launching uvicorn server with {python_exe}...")
    server_process = subprocess.Popen(
        [python_exe, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "4000"],
        cwd=root_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    try:
        # Wait up to 5 seconds for server to be responsive
        time.sleep(3.0)

        # Run verification checks
        verify_script = os.path.join(root_dir, "scripts", "verify_server.py")
        print("Running verification checks...")
        verify_res = subprocess.run([python_exe, verify_script], cwd=root_dir, capture_output=True, text=True)
        print("--- VERIFY OUTPUT ---")
        print(verify_res.stdout)
        if verify_res.stderr:
            print("--- VERIFY ERROR ---")
            print(verify_res.stderr)

        if verify_res.returncode != 0:
            raise RuntimeError(f"Verification failed with code {verify_res.returncode}")

    finally:
        print("Stopping uvicorn server...")
        server_process.terminate()
        try:
            out, _ = server_process.communicate(timeout=3)
            # Save server log to docs/server_run.log
            docs_dir = os.path.join(root_dir, "docs")
            os.makedirs(docs_dir, exist_ok=True)
            with open(os.path.join(docs_dir, "server_run.log"), "w", encoding="utf-8") as f:
                f.write(out or "")
            print("Server logs saved to docs/server_run.log")
        except Exception as e:
            server_process.kill()
            print(f"Server killed: {e}")

if __name__ == "__main__":
    main()
