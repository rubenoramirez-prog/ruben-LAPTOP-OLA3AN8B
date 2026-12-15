import pytest
from datetime import date, timedelta
from fastapi.testclient import TestClient

try:
    from domain.models import Member, Workout, TrainingPhase, Metric
    from application.services import TrainingPlanService
    from infrastructure.repository import SQLiteMemberRepository
    from main import app, repo, startup_event
except ImportError:
    from apps.runners_sin_edad.domain.models import Member, Workout, TrainingPhase, Metric
    from apps.runners_sin_edad.application.services import TrainingPlanService
    from apps.runners_sin_edad.infrastructure.repository import SQLiteMemberRepository
    from apps.runners_sin_edad.main import app, repo, startup_event

client = TestClient(app)

def test_domain_workout_validation():
    # Valid RPE
    w = Workout(id="w1", date=date.today(), description="Easy run", target_rpe=5)
    assert w.target_rpe == 5
    assert not w.completed

    # Invalid target RPE < 1
    with pytest.raises(ValueError):
        Workout(id="w2", date=date.today(), description="Bad run", target_rpe=0)

    # Invalid target RPE > 10
    with pytest.raises(ValueError):
        Workout(id="w3", date=date.today(), description="Bad run", target_rpe=11)

def test_service_and_repository(tmp_path):
    db_file = tmp_path / "test_runners.db"
    repository = SQLiteMemberRepository(db_path=str(db_file))
    service = TrainingPlanService(repository)

    # Create member
    member = Member(
        id="test-athlete-1",
        name="Carlos Test",
        email="carlos@test.com",
        birth_date=date(1990, 1, 1),
        current_phase=TrainingPhase.BASE,
        start_date=date(2026, 11, 16)
    )
    repository.save(member)

    # Find member
    found = repository.find_by_id("test-athlete-1")
    assert found is not None
    assert found.name == "Carlos Test"
    assert found.current_phase == TrainingPhase.BASE

    # Assign workout via service
    workout = Workout(id="wo-1", date=date(2026, 11, 16), description="Trote suave 30m", target_rpe=5)
    service.assign_workout("test-athlete-1", workout)

    updated_member = repository.find_by_id("test-athlete-1")
    assert len(updated_member.workouts) == 1
    assert updated_member.workouts[0].description == "Trote suave 30m"

    # Complete workout success
    service.complete_workout("test-athlete-1", "wo-1", completed=True, rpe=6, notes="Me sentí excelente")
    completed_member = repository.find_by_id("test-athlete-1")
    assert completed_member.workouts[0].completed is True
    assert completed_member.workouts[0].actual_rpe == 6
    assert completed_member.workouts[0].notes == "Me sentí excelente"

    # Uncheck/deselect workout success (completed = False)
    service.complete_workout("test-athlete-1", "wo-1", completed=False, rpe=5, notes="Pendiente")
    unchecked_member = repository.find_by_id("test-athlete-1")
    assert unchecked_member.workouts[0].completed is False
    assert unchecked_member.workouts[0].actual_rpe is None

    # Complete workout error: invalid RPE
    with pytest.raises(ValueError):
        service.complete_workout("test-athlete-1", "wo-1", completed=True, rpe=12)

    # Complete workout error: workout not found
    with pytest.raises(ValueError):
        service.complete_workout("test-athlete-1", "non-existent", completed=True, rpe=5)

    # Complete workout error: member not found
    with pytest.raises(ValueError):
        service.complete_workout("missing-member", "wo-1", completed=True, rpe=5)

def test_api_endpoints():
    startup_event()
    # Health endpoint
    response = client.get("/health")
    assert response.status_code == 200
    assert "Runners Sin Edad API" in response.json()["message"]

    # Root endpoint (Dashboard HTML)
    response = client.get("/")
    assert response.status_code == 200
    assert "<html" in response.text.lower()

    # List members (should include demo runner from startup)
    response = client.get("/members/")
    assert response.status_code == 200
    members = response.json()
    assert isinstance(members, list)
    assert len(members) >= 1

    # Get specific demo member
    response = client.get("/members/runner-demo")
    assert response.status_code == 200
    data = response.json()
    assert "name" in data

    # Get non-existent member
    response = client.get("/members/non-existent-999")
    assert response.status_code == 404

    # Coach login success
    response = client.post("/api/auth/login", json={"username": "coach", "password": "atumarca2026"})
    assert response.status_code == 200
    assert response.json()["status"] == "authenticated"

    # Coach login failure
    response = client.post("/api/auth/login", json={"username": "coach", "password": "wrongpassword"})
    assert response.status_code == 401

    # WhatsApp export for demo member
    response = client.get("/api/members/runner-demo/whatsapp-export")
    assert response.status_code == 200
    assert "whatsapp_text" in response.json()
    assert "A TU MARCA" in response.json()["whatsapp_text"]

def test_import_markdown_endpoint():
    startup_event()
    md_sample = """# Plan 5K · Alberto Test
DATOS DEL CORREDOR
- Nombre: Alberto Test
- Edad: 40
- Meta: 5K
**Semana 1**
| Día | Sesión | Detalle | RPE |
| --- | --- | --- | --- |
| Lunes | Trote | Suave | 4 |
"""
    response = client.post("/api/members/import-markdown", json={"markdown_content": md_sample})
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "imported"
    assert data["name"] == "Alberto Test"
    assert data["workouts_count"] >= 1

def test_methodology_and_dashboard_integrity():
    startup_event()
    # Check runner-demo (Renata)
    res = client.get("/members/runner-demo")
    assert res.status_code == 200
    data = res.json()
    meth = data.get("methodology_markdown", "")
    assert "4." in meth
    assert "8." in meth

    # Check luis-arturo-gutierrez
    res_luis = client.get("/members/luis-arturo-gutierrez")
    assert res_luis.status_code == 200
    data_luis = res_luis.json()
    meth_luis = data_luis.get("methodology_markdown", "")
    assert "23:14 en 5K" in meth_luis
    assert "8." in meth_luis

def test_training_load_api():
    startup_event()
    res = client.get("/api/members/runner-demo/training-load")
    assert res.status_code == 200
    data = res.json()
    assert "acute_load" in data
    assert "chronic_load" in data
    assert "acwr" in data
    assert "zone" in data
    assert "history" in data

def test_wma_api():
    startup_event()
    res = client.get("/api/members/runner-demo/wma")
    assert res.status_code == 200
    data = res.json()
    assert "age" in data
    assert "wma_factor" in data
    assert "age_graded_percentage" in data
    assert "category" in data


