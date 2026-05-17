# models.py
from datetime import datetime
class Reservation:
    def __init__(self, client_name: str, room_number: int, 
                 arrival_date: str, departure_date: str, reservation_id=None, price_per_night: float = 100.0,
                 client_email: str = "", advance_paid: float = 0.0):
        self.id = reservation_id
        self.client_name = client_name.strip().title()
        self.room_number = int(room_number)
        self.arrival_date = arrival_date.strip()
        self.departure_date = departure_date.strip()
        self.price_per_night = price_per_night
        self.client_email = client_email.strip()
        self.advance_paid = advance_paid

    def to_dict(self):
        return {
            "id": self.id,
            "client_name": self.client_name,
            "room_number": self.room_number,
            "arrival_date": self.arrival_date,
            "departure_date": self.departure_date,
            "price_per_night": self.price_per_night,
            "client_email": self.client_email,
            "advance_paid": self.advance_paid
        }
    @property

    def total_price(self):
        arrival = datetime.strptime(self.arrival_date, "%Y-%m-%d")
        departure = datetime.strptime(self.departure_date, "%Y-%m-%d")
        nights = (departure - arrival).days
        return nights * self.price_per_night

    @property
    def advance_required(self):
        """15% du montant total"""
        return round(self.total_price * 0.15, 2)
    
    @classmethod
    def from_dict(cls, data: dict):
        return cls(
            client_name=data["client_name"],
            room_number=data["room_number"],
            arrival_date=data["arrival_date"],
            departure_date=data["departure_date"],
            reservation_id=data.get("id"),
            price_per_night=data.get("price_per_night", 100.0),
            client_email=data.get("client_email", ""),
            advance_paid=data.get("advance_paid", 0.0)
        )