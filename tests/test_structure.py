"""Folder rule (GUIDELINES 5a, D-34): backend, frontend, data and the rest never mix."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FRONTEND_EXT = {".html", ".htm", ".css", ".js", ".jsx", ".ts", ".tsx", ".png", ".jpg", ".jpeg", ".svg", ".ico", ".webp"}
DATA_EXT = {".csv", ".tsv", ".xlsx", ".joblib", ".pkl"}
CODE_EXT = {".py", ".js", ".ts", ".html", ".css"}


def _files(folder):
    """All files in a folder, skipping caches."""
    base = ROOT / folder
    if not base.exists():
        return []
    return [p for p in base.rglob("*") if p.is_file() and "__pycache__" not in p.parts]


def _bad(folder, banned):
    """Files in folder whose extension is banned there."""
    return [str(p.relative_to(ROOT)) for p in _files(folder) if p.suffix.lower() in banned]


def test_backend_has_no_frontend_or_data_files():
    assert _bad("backend", FRONTEND_EXT | DATA_EXT) == []


def test_frontend_has_no_python_or_data_files():
    assert _bad("frontend", {".py"} | DATA_EXT) == []


def test_data_has_no_code():
    assert _bad("data", CODE_EXT) == []


def test_models_and_results_have_no_code():
    assert _bad("models", CODE_EXT) == [] and _bad("results", CODE_EXT) == []


def test_backend_python_has_no_html_strings():
    """Backend sends data; HTML belongs in frontend/templates."""
    offenders = [str(p.relative_to(ROOT)) for p in _files("backend")
                 if p.suffix == ".py" and any(tag in p.read_text(encoding="utf-8").lower()
                                              for tag in ("<html", "<div", "<body", "<!doctype"))]
    assert offenders == []
