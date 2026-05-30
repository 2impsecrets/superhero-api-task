import json
import pytest
import requests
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
    },
    {
        "id": 5,
        "name": "Broken Data Hero",
    },
    {
        "id": 6,
        "name": "Alien Twin 1",
        "appearance": {"gender": "Alien", "height": ["200 cm"]},
        "work": {"occupation": "Invader"}
    },
    {
        "id": 7,
        "name": "Alien Twin 2",
        "appearance": {"gender": "Alien", "height": ["200 cm"]},
        "work": {"occupation": "Invader"}
    }
]

@pytest.fixture(autouse=True)
def setup_mock_data(monkeypatch, tmp_path):
    test_file = tmp_path / "test_data.json"
    test_file.write_text(json.dumps(MOCK_DATA), encoding='utf-8')
    monkeypatch.setattr("main.LOCAL_DATA_FILE", str(test_file))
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

def test_case_insensitivity():
    hero_lower = get_tallest_hero("male", True)
    hero_mixed = get_tallest_hero("MaLe", True)
    assert hero_lower["name"] == "Working Tall Guy"
    assert hero_mixed["name"] == "Working Tall Guy"

def test_broken_json_missing_keys():
    # Пустой пол
    hero = get_tallest_hero("-", False)
    assert hero is not None
    assert hero["name"] == "Broken Data Hero"

def test_same_height_tie():
    hero = get_tallest_hero("Alien", True)
    assert hero is not None
    assert hero["name"] == "Alien Twin 1"

def test_empty_database(monkeypatch, tmp_path):
    # Симуляция пустого ответа от API
    empty_file = tmp_path / "empty.json"
    empty_file.write_text("[]", encoding='utf-8')
    monkeypatch.setattr("main.LOCAL_DATA_FILE", str(empty_file))
    
    assert get_tallest_hero("Male", True) is None

def test_height_parsing():
    assert _get_height_cm(["6'2", "188 cm"]) == 188
    assert _get_height_cm(["-", "0 cm"]) == 0
    assert _get_height_cm(["2.0 meters", "6'6"]) == 200
    assert _get_height_cm(["-", "just words"]) == 0
    assert _get_height_cm([]) == 0

def test_api_network_error(monkeypatch, tmp_path):
    monkeypatch.setattr("main.LOCAL_DATA_FILE", str(tmp_path / "not_exists.json"))
    with pytest.raises(requests.exceptions.RequestException):
        get_tallest_hero("Male", True)

def test_occupation_is_null_or_empty(monkeypatch, tmp_path):
    edge_data = [
        {"name": "Empty Job", "appearance": {"gender": "Male", "height": ["100 cm"]}, "work": {"occupation": ""}},
        {"name": "Null Job", "appearance": {"gender": "Female", "height": ["100 cm"]}, "work": {"occupation": None}}
    ]
    test_file = tmp_path / "edge_data.json"
    test_file.write_text(json.dumps(edge_data), encoding='utf-8')
    monkeypatch.setattr("main.LOCAL_DATA_FILE", str(test_file))
    assert get_tallest_hero("Male", False)["name"] == "Empty Job"
    assert get_tallest_hero("Female", False)["name"] == "Null Job"

def test_all_matching_heroes_have_zero_height(monkeypatch, tmp_path):
    weird_data = [
        {"name": "Unknown 1", "appearance": {"gender": "Male", "height": ["-"]}, "work": {"occupation": "Plumber"}},
        {"name": "Unknown 2", "appearance": {"gender": "Male", "height": ["0 cm"]}, "work": {"occupation": "Driver"}}
    ]
    test_file = tmp_path / "weird_data.json"
    test_file.write_text(json.dumps(weird_data), encoding='utf-8')
    monkeypatch.setattr("main.LOCAL_DATA_FILE", str(test_file))
    
    hero = get_tallest_hero("Male", True)
    assert hero is not None
    assert hero["name"] == "Unknown 1"