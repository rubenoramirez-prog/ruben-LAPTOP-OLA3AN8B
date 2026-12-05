import time
import multiprocessing
import requests
import uvicorn
try:
    from apps.runners_sin_edad.main import app
except ImportError:
    from main import app

def run_server():
    uvicorn.run(app, host="127.0.0.1", port=8001, log_level="warning")

def test_local_server_integration():
    # Start server in a background process
    server_process = multiprocessing.Process(target=run_server, daemon=True)
    server_process.start()

    # Wait for server to boot up
    time.sleep(2)

    try:
        base_url = "http://127.0.0.1:8001"

        # 1. Test root endpoint
        res = requests.get(f"{base_url}/")
        assert res.status_code == 200
        assert "Runners Sin Edad API" in res.json().get("message", "")

        # 2. Test members list endpoint
        res = requests.get(f"{base_url}/members/")
        assert res.status_code == 200
        assert isinstance(res.json(), list)

        # 3. Test coach panel HTML serving
        res = requests.get(f"{base_url}/coach")
        assert res.status_code == 200
        assert "<html" in res.text.lower()

        # 4. Test dashboard HTML serving
        res = requests.get(f"{base_url}/dashboard")
        assert res.status_code == 200
        assert "<html" in res.text.lower()

        # 5. Test login API
        res = requests.post(f"{base_url}/api/auth/login", json={"username": "coach", "password": "atumarca2026"})
        assert res.status_code == 200
        assert res.json().get("status") == "authenticated"

        # 6. Test WhatsApp export API
        res = requests.get(f"{base_url}/api/members/runner-demo/whatsapp-export")
        assert res.status_code == 200
        assert "whatsapp_text" in res.json()

        print("All local server integration tests passed successfully!")

    finally:
        server_process.terminate()
        server_process.join(timeout=3)
        if server_process.is_alive():
            server_process.kill()

if __name__ == "__main__":
    test_local_server_integration()
