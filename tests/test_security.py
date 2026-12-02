import inspect
import runpy
from unittest.mock import Mock

import pytest
import yaml
from flask import Flask


def test_search_binds_the_term(client, monkeypatch):
    db = Mock()
    db.execute.return_value.fetchall.return_value = []
    monkeypatch.setattr("app.routes.get_db", lambda: db)

    response = client.get("/tasks/search", query_string={"q": "recette"})

    assert response.status_code == 200
    statement, parameters = db.execute.call_args.args
    assert "LIKE ?" in statement
    assert parameters == ("%recette%",)


def test_import_uses_the_safe_yaml_loader(client, monkeypatch):
    signature = inspect.signature(yaml.load)
    load = Mock(return_value=["Préparer la recette"])
    monkeypatch.setattr(yaml, "load", load)

    response = client.post("/tasks/import", data="- Préparer la recette")

    assert response.status_code == 201
    call = signature.bind(*load.call_args.args, **load.call_args.kwargs)
    assert call.arguments["Loader"] is yaml.SafeLoader
    assert response.get_json() == {"imported": 1}


def test_search_supports_apostrophes_in_titles(client):
    client.post("/tasks", json={"title": "Réunir l'équipe"})
    client.post("/tasks", json={"title": "Préparer le rapport"})

    response = client.get("/tasks/search", query_string={"q": "l'équipe"})

    assert response.status_code == 200
    assert [task["title"] for task in response.get_json()] == ["Réunir l'équipe"]


def test_import_persists_a_list_of_titles(client):
    response = client.post("/tasks/import", data="- Préparer la recette\n- Relire le rapport")

    assert response.status_code == 201
    assert response.get_json() == {"imported": 2}
    assert [task["title"] for task in client.get("/tasks").get_json()] == [
        "Préparer la recette",
        "Relire le rapport",
    ]


@pytest.mark.parametrize(
    "document", ["[", "titre: recette", "- recette\n- [rapport]", "- 2026-02-30"]
)
def test_import_rejects_invalid_documents_without_writing(client, document):
    assert client.post("/tasks/import", data=document).status_code == 400
    assert client.get("/tasks").get_json() == []


def test_dev_server_stays_local_with_debug_disabled(monkeypatch):
    app = Flask(__name__)
    run = Mock()
    monkeypatch.setattr(app, "run", run)
    monkeypatch.setattr("app.create_app", lambda: app)
    monkeypatch.setenv("FLASK_DEBUG", "1")

    runpy.run_module("wsgi", run_name="__main__")

    run.assert_called_once_with(host="127.0.0.1", port=8000, debug=False)
