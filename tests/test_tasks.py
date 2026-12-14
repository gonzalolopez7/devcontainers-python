import pytest

from src.tasks import completion_rate, normalize_title


def test_normalize_title_cleans_whitespace():
    assert normalize_title("   Configurar   Dev   Container  ") == (
        "Configurar Dev Container"
    )


def test_normalize_title_raises_on_empty_string():
    with pytest.raises(ValueError, match="no puede estar vacío"):
        normalize_title("   \t\n  ")


def test_completion_rate_calculates_percentage():
    tasks = [
        {"title": "Crear Dockerfile", "done": True},
        {"title": "Configurar ruff", "done": True},
        {"title": "Conectar PostgreSQL", "done": False},
    ]
    assert completion_rate(tasks) == 66.67


def test_completion_rate_empty_list_returns_zero():
    assert completion_rate([]) == 0.0
