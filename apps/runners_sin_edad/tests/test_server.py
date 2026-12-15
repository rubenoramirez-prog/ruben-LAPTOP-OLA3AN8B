from fastapi.testclient import TestClient
try:
    from main import app, startup_event
except ImportError:
    from apps.runners_sin_edad.main import app, startup_event

client = TestClient(app)

def test_local_server_integration():
    startup_event()

    # 1. Test health endpoint
    res = client.get("/health")
    assert res.status_code == 200
    assert "Runners Sin Edad API" in res.json().get("message", "")

    # 1b. Test root endpoint (Dashboard HTML)
    res = client.get("/")
    assert res.status_code == 200
    assert "<html" in res.text.lower()

    # 2. Test members list endpoint
    res = client.get("/members/")
    assert res.status_code == 200
    assert isinstance(res.json(), list)

    # 3. Test coach panel HTML serving
    res = client.get("/coach")
    assert res.status_code == 200
    assert "<html" in res.text.lower()

    # 4. Test dashboard HTML serving
    res = client.get("/dashboard")
    assert res.status_code == 200
    assert "<html" in res.text.lower()

    # 5. Test login API
    res = client.post("/api/auth/login", json={"username": "coach", "password": "atumarca2026"})
    assert res.status_code == 200
    assert res.json().get("status") == "authenticated"

    # 6. Test WhatsApp export API
    res = client.get("/api/members/luis-arturo-gutierrez/whatsapp-export")
    assert res.status_code == 200
    assert "whatsapp_text" in res.json()

    # 7. Test Analytics API
    res = client.get("/api/members/luis-arturo-gutierrez/analytics")
    assert res.status_code == 200
    analytics = res.json()
    assert "compliance_rate" in analytics
    assert "load_status" in analytics
    assert "vo2_history" in analytics
    assert "predictions" in analytics

    # 8. Test AI Feedback API
    res = client.post("/api/members/luis-arturo-gutierrez/feedback")
    assert res.status_code == 200
    feedback = res.json()
    assert "feedback" in feedback
    assert "completion_rate" in feedback

    print("All local server integration tests passed successfully!")

if __name__ == "__main__":
    test_local_server_integration()
