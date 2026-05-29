import json
import pytest
from main import get_tallest_hero, _get_height_cm

MOCK_DATA = [
    {
        "id": 1,
        "name": "Working Tall Guy",
        "appearance": {"gender": "Male", "height": ["6'6", "198 cm"]},
        "work": {"occupation": "Software Engineer"}
    },
    {
        "id": 2,
        "name": "Jobless Giant",
        "appearance": {"gender": "Male", "height": ["7'2", "218 cm"]},
        "work": {"occupation": "-"}
    },
    {
        "id": 3,
        "name": "Working Short Girl",
        "appearance": {"gender": "Female", "height": ["5'2", "157 cm"]},
        "work": {"occupation": "Doctor"}
    },
    {
        "id": 4,
        "name": "Unknown Height Guy",
        "appearance": {"gender": "Male", "height": ["-", "0 cm"]},
        "work": {"occupation": "Plumber"}
    }
]

@pytest.fixture(autouse=True)
def setup_mock_data(monkeypatch, tmp_path):
    # Подменяем файл данных на тестовый, чтобы тесты не зависели от интернета
    test_file = tmp_path / "test_data.json"
    test_file.write_text(json.dumps(MOCK_DATA), encoding='utf-8')
    monkeypatch.setattr("main.LOCAL_DATA_FILE", str(test_file))
    # Ломаем URL, чтобы убедиться, что тесты точно не берут данные из сети
    monkeypatch.setattr("main.API_URL", "http://invalid-url-to-fail-if-called")

def test_get_tallest_male_with_work():
    hero = get_tallest_hero("Male", True)
    assert hero is not None
    assert hero["name"] == "Working Tall Guy"

def test_get_tallest_male_without_work():
    hero = get_tallest_hero("Male", False)
    assert hero is not None
    assert hero["name"] == "Jobless Giant"

def test_get_tallest_female_with_work():
    hero = get_tallest_hero("Female", True)
    assert hero is not None
    assert hero["name"] == "Working Short Girl"

def test_no_match_returns_none():
    hero = get_tallest_hero("Female", False)
    assert hero is None

def test_height_parsing():
    assert _get_height_cm(["6'2", "188 cm"]) == 188
    assert _get_height_cm(["-", "0 cm"]) == 0
    assert _get_height_cm(["2.0 meters", "6'6"]) == 200
    assert _get_height_cm(["-", "just words"]) == 0