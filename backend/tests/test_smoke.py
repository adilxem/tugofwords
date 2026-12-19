# (a) What it does: runs a trivial assert check inside a test_-prefixed function.
# (b) Why: smoke test to prove pytest is installed and discovers tests before we write real tugofwords logic in Phase 1.
# (c) What it connects to: pytest discovers this file via tests/test_*.py, and later GitHub Actions CI will run it on every push.

def test_smoke():
    assert 5 == 5