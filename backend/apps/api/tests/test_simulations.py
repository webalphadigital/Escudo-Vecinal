from fastapi.testclient import TestClient

from app.main import app
from app.routers import simulations

client = TestClient(app)


class Query:
    def __init__(self, table):
        self.table_name = table

    def select(self, *_args, **_kwargs):
        return self

    def eq(self, *_args, **_kwargs):
        return self

    def limit(self, *_args, **_kwargs):
        return self

    def insert(self, row):
        self.inserted = row
        return self

    def execute(self):
        if self.table_name == "simulations":
            return type("Result", (), {"data": [{
                "id": "sample",
                "options": ["A", "B", "C"],
                "correct_option": 1,
                "feedback_ok": "Correcto",
                "feedback_bad": "Revisá",
            }]})()
        return type("Result", (), {"data": []})()


class FakeDB:
    def table(self, name):
        return Query(name)


def test_answer_rejects_negative_option_before_database_access():
    response = client.post("/api/simulations/sample/answer", json={"option": -1})
    assert response.status_code == 422


def test_answer_rejects_option_outside_simulation_choices(monkeypatch):
    monkeypatch.setattr(simulations, "db", FakeDB)
    response = client.post("/api/simulations/sample/answer", json={"option": 3})
    assert response.status_code == 422
    assert response.json()["detail"] == "Opción inválida"


def test_answer_returns_feedback_and_correct_option_without_leaking_other_fields(monkeypatch):
    monkeypatch.setattr(simulations, "db", FakeDB)
    monkeypatch.setattr(simulations, "verified_municipality_for_user", lambda user: None)
    response = client.post("/api/simulations/sample/answer", json={"option": 1})
    assert response.status_code == 200
    assert response.json() == {
        "correct": True,
        "correct_option": 1,
        "feedback": "Correcto",
    }
