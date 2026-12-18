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

@pytest.mark.parametrize("code, expected", [
    (
        "import os as operating\noperating.system(cmd)",
        "command injection",
    ),
    (
        "from subprocess import run\nrun(cmd, shell=True)",
        "shell=True",
    ),
    (
        "from hashlib import md5\nmd5(data)",
        "Weak cryptographic",
    ),
    (
        "import pickle as p\np.loads(data)",
        "pickle deserialization",
    ),
    (
        "dill.loads(data)",
        "dill deserialization",
    ),
    (
        "marshal.loads(data)",
        "marshal deserialization",
    ),
    (
        'cursor.execute("SELECT * FROM users WHERE id={}".format(uid))',
        "SQL injection",
    ),
    (
        "requests.get(url, verify=False)",
        "TLS certificate verification",
    ),
    (
        "httpx.get(url, verify=False)",
        "TLS certificate verification",
    ),
    (
        "ssl._create_unverified_context()",
        "Insecure SSL context",
    ),
    (
        "random.randint(1000, 9999)",
        "Non-cryptographic random",
    ),
    (
        "xml.dom.minidom.parseString(data)",
        "unsafe XML parsing",
    ),
])
def test_extended_security_detection(code, expected):
    result = analyze_python_code(code)

    assert result["status"] == "success"

    assert any(
        issue["type"] == "Security"
        and expected.lower() in issue["message"].lower()
        for issue in result["issues"]
    )


@pytest.mark.parametrize("code", [
    "requests.get(url, verify=True)",
    "httpx.get(url)",
    "ssl.create_default_context()",
    "secrets.token_hex(32)",
    "secrets.token_urlsafe(32)",
    "yaml.load(data, yaml.SafeLoader)",
    "from yaml import SafeLoader\nimport yaml\nyaml.load(data, Loader=SafeLoader)",
    "import hashlib as h\nh.sha256(data)",
    "from subprocess import run\nrun(cmd, shell=False)",
    'cursor.execute("SELECT * FROM users WHERE id=?", (uid,))',
])
def test_extended_safe_code(code):
    result = analyze_python_code(code)

    assert result["status"] == "success"

    assert not any(
        issue["type"] == "Security"
        for issue in result["issues"]
    )
