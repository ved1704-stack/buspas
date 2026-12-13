class Booking:
    def __init__(self, booking_id, bus_id, passenger_name, fare, status="CONFIRMED", seats=[]):
        self.booking_id = booking_id
        self.bus_id = bus_id
        self.passenger_name = passenger_name
        self.fare = fare
        self.status = status
        self.seats = seats
        self.refund = 0.0


class Bus:
    def __init__(self, bus_id, total_seats, base_fare):
        self.bus_id = bus_id
        self.total_seats = total_seats
        self.base_fare = base_fare
        self.booked_seats = {}   # seat_number -> booking_id
        self.waitlist = []       # queue of booking_ids

    def available_seats(self):
        return [s for s in range(0, self.total_seats) if s not in self.booked_seats]