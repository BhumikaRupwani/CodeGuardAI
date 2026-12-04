import pytest

from ai_engine.code_quality.analyzer import analyze_python_code


@pytest.mark.parametrize("code, expected", [
    ("os.system(command)", "command injection"),
    ("os.popen(command)", "command injection"),
    ("subprocess.run(cmd, shell=True)", "shell=True"),
    ("hashlib.md5(data)", "Weak cryptographic"),
    ("hashlib.sha1(data)", "Weak cryptographic"),
    ("pickle.load(file)", "pickle deserialization"),
    ("pickle.loads(data)", "pickle deserialization"),
    ("yaml.unsafe_load(data)", "YAML deserialization"),
    ("yaml.load(data)", "safe loader"),
    ("tempfile.mktemp()", "temporary file"),
    ('cursor.execute(f"SELECT * FROM users WHERE id={uid}")',
     "SQL injection"),
    ('cursor.execute("SELECT * FROM users WHERE id=" + uid)',
     "SQL injection"),
])
def test_security_detection(code, expected):
    result = analyze_python_code(code)

    assert result["status"] == "success"

    assert any(
        issue["type"] == "Security"
        and expected.lower() in issue["message"].lower()
        for issue in result["issues"]
    )


@pytest.mark.parametrize("code", [
    "subprocess.run(cmd, shell=False)",
    "hashlib.sha256(data)",
    "yaml.safe_load(data)",
    'cursor.execute("SELECT * FROM users WHERE id=?", (uid,))',
])
def test_safe_code(code):
    result = analyze_python_code(code)

    assert result["status"] == "success"
    assert not any(
        issue["type"] == "Security"
        for issue in result["issues"]
    )
