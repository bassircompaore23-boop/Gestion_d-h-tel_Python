# database.py
import json
import os
from models import Reservation

class Database:
    def __init__(self, filename="data/reservations.json"):
        self.filename = filename
        self.ensure_directory()

    def ensure_directory(self):
        os.makedirs(os.path.dirname(self.filename), exist_ok=True)

    def load(self):
        try:
            if os.path.exists(self.filename):
                with open(self.filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return [Reservation.from_dict(item) for item in data]
            return []
        except Exception:
            return []

    def save(self, reservations):
        try:
            # Dédoublonner avant sauvegarde
            seen = set()
            unique = []
            for r in reservations:
                key = (r.client_name, r.room_number, r.arrival_date, r.departure_date)
                if key not in seen:
                    seen.add(key)
                    unique.append(r)

            data = [r.to_dict() for r in unique]
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=4)
            return True
        except Exception:
            return False