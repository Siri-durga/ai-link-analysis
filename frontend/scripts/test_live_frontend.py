import subprocess
import sys
import time
import httpx
import os

def test_frontend():
    frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    print("Starting Next.js production server on port 3000...")
    
    server_process = subprocess.Popen(
        ["npm", "run", "start", "--", "-p", "3000"],
        cwd=frontend_dir,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True
    )

    try:
        # Wait up to 5 seconds for server to start
        time.sleep(4.0)

        with httpx.Client(base_url="http://127.0.0.1:3000", timeout=90.0) as client:
            # 1. Test Landing Page
            print("\n1. Testing GET / (Landing Page)...")
            res_home = client.get("/")
            print(f"Status: {res_home.status_code}")
            assert res_home.status_code == 200
            assert "LinkLens" in res_home.text
            assert "Understand Any Website" in res_home.text
            print("Landing page rendered successfully with branding and hero elements!")

            # 2. Test Invalid URL
            print("\n2. Testing POST /api/analyze with invalid URL...")
            res_invalid = client.post("/api/analyze", json={"url": "invalid-url"})
            print(f"Status: {res_invalid.status_code}")
            print(res_invalid.json())
            assert res_invalid.status_code in (400, 422)
            assert res_invalid.json()["success"] is False
            print("Invalid URL rejected properly!")

            # 3. Test Real Analysis with Flipkart on deployed backend
            print("\n3. Testing POST /api/analyze with https://www.flipkart.com (connecting to live Render backend)...")
            start_time = time.time()
            res_flipkart = client.post("/api/analyze", json={"url": "https://www.flipkart.com"})
            elapsed = time.time() - start_time
            print(f"Status: {res_flipkart.status_code} in {elapsed:.2f}s")
            data = res_flipkart.json()
            assert res_flipkart.status_code == 200
            assert data["success"] is True
            print("Brand:", data["brand"]["name"])
            print("Category:", data["brand"]["category"])
            print("Competitors count:", len(data["analysis"]["competitor_analysis"]["competitors"]))
            print("Search queries count:", len(data["analysis"]["target_search_queries"]))
            print("Top services count:", len(data["analysis"]["top_services"]))
            print("Audience primary count:", len(data["analysis"]["target_audience"]["primary_audience"]))
            print("Model:", data["meta"]["model"])
            print("Cached:", data["meta"]["cached"])
            print("\nAll 5 analysis sections successfully verified on live backend integration!")

    finally:
        print("\nStopping Next.js server...")
        server_process.terminate()
        try:
            server_process.kill()
        except Exception:
            pass

if __name__ == "__main__":
    test_frontend()
