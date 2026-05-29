import urllib.request
import json

url = "https://akabab.github.io/superhero-api/api/all.json"
print("Скачиваем данные API для анализа...")

with urllib.request.urlopen(url) as response:
    data = json.loads(response.read().decode('utf-8'))

weird_heights = set()
occupations_without_work = set()

for hero in data:
    heights = hero.get('appearance', {}).get('height', [])
    for h in heights:
        if 'cm' not in h and 'meters' not in h:
            weird_heights.add(h)
        elif h in ('0 cm', '- cm'):
            weird_heights.add(h)
            
    occ = hero.get('work', {}).get('occupation', '')
    if not occ or len(occ.strip()) <= 4 or occ.strip().lower() in ('none', 'null', '-', 'n/a'):
        occupations_without_work.add(occ)

print("\nНестандартные значения роста")
for wh in sorted(weird_heights):
    print(f"'{wh}'")

print("\nЗначения работы, похожие на безработицу")
for occ in sorted(occupations_without_work):
    print(f"'{occ}'")