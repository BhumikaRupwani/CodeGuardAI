import inspect

import pytest

from ai_engine.code_quality import analyzer

functions = [
    func for name, func in inspect.getmembers(analyzer, inspect.isfunction)
    if func.__module__ == analyzer.__name__
    and not name.startswith("_")
]

assert len(functions) == 1, "Check analyzer function name"

analyze = functions[0]


def test_clean_code():
    result = analyze("x = 10\nprint(x)")
    assert result["status"] == "success"
    assert result["total_issues"] == 0


def test_invalid_syntax():
    result = analyze("def broken(")
    assert result["status"] == "error"
    assert result["total_issues"] >= 1


@pytest.mark.parametrize("code", [
    "x = 10 / 0",
    "x = 10 // 0",
    "x = 10 % 0",
])
def test_division_by_zero(code):
    result = analyze(code)
    assert result["total_issues"] >= 1


@pytest.mark.parametrize("code", [
    "eval(user_input)",
    "exec(user_input)",
])
def test_unsafe_functions(code):
    result = analyze(code)
    assert result["total_issues"] >= 1


@pytest.mark.parametrize("name", [
    "password", "secret", "api_key", "token"
])
def test_hardcoded_credentials(name):
    result = analyze(f'{name} = "dummy_test_value"')
    assert result["total_issues"] >= 1


def test_bare_except():
    result = analyze("try:\n    x = 1\nexcept:\n    pass")
    assert result["total_issues"] >= 1


def test_multiple_issues():
    code = 'password = "dummy"\nx = 10 / 0\neval(data)'
    result = analyze(code)
    assert result["total_issues"] >= 3


def test_empty_code():
    result = analyze("")
    assert result["status"] == "success"
    assert result["total_issues"] == 0
