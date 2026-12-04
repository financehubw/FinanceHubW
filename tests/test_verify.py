import verify


def test_json_pass():
    assert verify._parse('{"verdict": "PASS", "reason": "all supported"}') == (True, "all supported")


def test_json_fail_after_thinking():
    ok, why = verify._parse("<think>PASS maybe</think> Final: {\"verdict\": \"FAIL\", \"reason\": \"wrong number\"}")
    assert ok is False and why == "wrong number"


def test_last_json_wins():
    ok, _ = verify._parse('{"verdict":"PASS","reason":"x"} then {"verdict":"FAIL","reason":"y"}')
    assert ok is False


def test_plain_text_verdict():
    assert verify._parse("After checking, FAIL")[0] is False
    assert verify._parse("Looks right. PASS")[0] is True


def test_unreadable_never_blocks():
    ok, why = verify._parse("I cannot help with that")
    assert ok is None and why.startswith("unreadable")


def test_fact_check_needs_min_passes(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x"); monkeypatch.setenv("MIN_PASSES", "2")
    for _, env, _ in verify.CHECKERS:
        if env != "GEMINI_API_KEY":
            monkeypatch.delenv(env, raising=False)
    monkeypatch.setattr(verify, "CHECKERS", [("A", "GEMINI_API_KEY", lambda p, n=200: '{"verdict":"PASS","reason":"ok"}')])
    ok, log = verify.fact_check("post", [{"publisher": "P", "title": "t", "summary": "s"}])
    assert ok is False and "need 2" in log[-1]


def test_one_fail_blocks(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "x")
    monkeypatch.setattr(verify, "CHECKERS", [
        ("A", "GEMINI_API_KEY", lambda p, n=200: '{"verdict":"PASS","reason":"ok"}'),
        ("B", "GEMINI_API_KEY", lambda p, n=200: '{"verdict":"FAIL","reason":"no"}'),
        ("C", "GEMINI_API_KEY", lambda p, n=200: '{"verdict":"PASS","reason":"ok"}')])
    ok, _ = verify.fact_check("post", [{"publisher": "P", "title": "t", "summary": "s"}])
    assert ok is False
