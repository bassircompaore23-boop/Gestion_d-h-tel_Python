import json

with open("data/reservations.json", "r", encoding="utf-8") as f:
    data = json.load(f)

seen = set()
unique = []
for r in data:
    key = (r["client_name"], r["room_number"], r["arrival_date"], r["departure_date"])
    if key not in seen:
        seen.add(key)
        unique.append(r)

with open("data/reservations.json", "w", encoding="utf-8") as f:
    json.dump(unique, f, ensure_ascii=False, indent=4)

print(f"Avant: {len(data)}, Après: {len(unique)}")