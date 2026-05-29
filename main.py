import json
import os
import requests

API_URL = "https://akabab.github.io/superhero-api/api/all.json"
LOCAL_DATA_FILE = "heroes_data.json"

def _get_heroes_data() -> list:
    """Скачивает данные и кэширует в локальный файл для ускорения работы."""
    if not os.path.exists(LOCAL_DATA_FILE):
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
        with open(LOCAL_DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(response.json(), f)
            
    with open(LOCAL_DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def _get_height_cm(heights: list) -> int:
    """Извлекает рост в сантиметрах, игнорируя имперскую систему и опечатки."""
    for h in heights:
        if 'cm' in h:
            try:
                return int(h.replace(' cm', ''))
            except ValueError:
                pass
        elif 'meters' in h:
            try:
                return int(float(h.replace(' meters', '')) * 100)
            except ValueError:
                pass
    return 0

def get_tallest_hero(gender: str, has_work: bool) -> dict | None:
    heroes = _get_heroes_data()
    
    tallest = None
    max_height = -1
    
    for hero in heroes:
        # Проверка пола
        hero_gender = hero.get('appearance', {}).get('gender', '-')
        if hero_gender.lower() != gender.lower():
            continue
            
        # Проверка наличия работы
        occupation = hero.get('work', {}).get('occupation', '-')
        is_working = bool(occupation and occupation != '-')
        
        if is_working != has_work:
            continue
            
        # Проверка роста
        raw_heights = hero.get('appearance', {}).get('height', [])
        height_cm = _get_height_cm(raw_heights)
        
        if height_cm > max_height:
            max_height = height_cm
            tallest = hero
            
    return tallest

if __name__ == '__main__':
    # Блок для ручного запуска и проверки
    hero = get_tallest_hero("Male", True)
    if hero:
        print(f"Самый высокий работающий мужчина: {hero['name']}")
        print(f"Рост: {hero['appearance']['height']}")