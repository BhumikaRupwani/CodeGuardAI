import pytest

from ai_engine.code_quality.javascript_analyzer import (
    analyze_javascript_code,
)
from ai_engine.code_quality.javascript_fixes import (
    get_javascript_fix,
)


@pytest.mark.parametrize("code, expected", [
    ('const password = "demo";', "hardcoded"),
    ('eval(userInput);', "eval"),
    ('console.log("test");', "console"),
    ('document.body.innerHTML = userInput;', "cross-site"),
    ('if (a == b) {}', "strict equality"),
])
def test_javascript_detection(code, expected):
    result = analyze_javascript_code(code)
    assert any(
        expected in issue["message"].lower()
        for issue in result["issues"]
    )


@pytest.mark.parametrize("message, expected", [
    ("Potential hardcoded credential.", "process.env"),
    ("Avoid unsafe eval() usage.", "JSON.parse"),
    ("Potential cross-site scripting risk.", "textContent"),
    ("Prefer strict equality.", "==="),
    ("Review debug console statements.", "Remove"),
])
def test_javascript_fixes(message, expected):
    assert expected in get_javascript_fix(message)


def test_clean_javascript():
    result = analyze_javascript_code("const total = 100;")
    assert result["total_issues"] == 0


def test_unknown_fix():
    assert get_javascript_fix("Unknown issue") is None

@pytest.mark.parametrize("code, expected", [
    ('element.outerHTML = input;', "cross-site"),
    ('element.insertAdjacentHTML("beforeend", input);', "cross-site"),
    ('child_process.exec(command);', "command injection"),
    ('crypto.createHash("md5");', "weak cryptographic"),
    ('const options = {rejectUnauthorized: false};', "tls"),
    ('document.writeln(input);', "cross-site"),
])
def test_extended_javascript_security(code, expected):
    result = analyze_javascript_code(code)
    assert any(
        expected in issue["message"].lower()
        for issue in result["issues"]
    )
