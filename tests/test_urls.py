import pytest

from parkur.providers import LOCAL, PRESETS, check_url


def test_own_servers():
    assert check_url("192.168.1.20:11434") == "http://192.168.1.20:11434/v1"
    assert check_url("http://100.101.1.2:8000/v1/") == "http://100.101.1.2:8000/v1"
    assert check_url("http://acer:8000/v1/chat/completions") == "http://acer:8000/v1"
    assert check_url("https://llm.ornek.com/v1") == "https://llm.ornek.com/v1"


def test_key_never_goes_out_in_the_clear():
    for bad in ("http://ornek.com/v1", "http://8.8.8.8/v1"):
        with pytest.raises(ValueError):
            check_url(bad, True)
        assert check_url(bad, False)


def test_presets():
    ids = [p["id"] for p in PRESETS + LOCAL]
    assert len(ids) == len(set(ids))
    assert all(p["base_url"].startswith("https://") for p in PRESETS)
