from models import Bus, Booking


class TicketingSystem:
    def __init__(self):
        self.buses = {}
        self.bookings = {}
        self._counter = 0

    def add_bus(self, bus_id, total_seats, base_fare):
        if total_seats <= 0 or base_fare <= 0:
            raise ValueError("Seats and base fare must be positive")
        self.buses[bus_id] = Bus(bus_id, total_seats, base_fare)

    def _next_id(self):
        self._counter += 1
        return f"BK-{self._counter:04d}"

    def book_ticket(self, bus_id, passenger_name, num_seats, is_senior=False):
        if bus_id not in self.buses:
            raise KeyError(f"Bus {bus_id} not found")
        if num_seats == 0 or num_seats < 0:
            raise ValueError("num_seats must be at least 1")

        bus = self.buses[bus_id]
        occupancy = len(bus.booked_seats) / bus.total_seats

        fare = bus.base_fare * num_seats
        if occupancy > 0.5:
            fare *= 1.20
        if is_senior:
            fare -= bus.base_fare * 0.15
        fare = round(fare, 2)

        available = bus.available_seats()
        booking_id = self._next_id()

        if len(available) >= num_seats:
            allocated = available[:num_seats]
            for seat in allocated:
                bus.booked_seats[seat] = booking_id
            booking = Booking(
                booking_id=booking_id,
                bus_id=bus_id,
                passenger_name=passenger_name,
                fare=fare,
                status="CONFIRMED",
                seats=allocated,
            )
        elif num_seats == 1:
            bus.waitlist.append(booking_id)
            booking = Booking(
                booking_id=booking_id,
                bus_id=bus_id,
                passenger_name=passenger_name,
                fare=fare,
                status="WAITLISTED",
            )
        else:
            raise ValueError("Not enough seats available")

        self.bookings[booking_id] = booking
        return booking

    def cancel_ticket(self, booking_id, hours_before_departure):
        if booking_id not in self.bookings:
            raise ValueError("Booking not found")

        booking = self.bookings[booking_id]
        bus = self.buses[booking.bus_id]

        if hours_before_departure > 24:
            refund = booking.fare
        elif hours_before_departure >= 6:
            refund = booking.fare * 0.5
        else:
            refund = 0.0

        if booking.status == "WAITLISTED":
            if booking_id in bus.waitlist:
                bus.waitlist.remove(booking_id)
        elif booking.status == "CONFIRMED":
            freed_seats = sorted(booking.seats)
            for seat in freed_seats:
                del bus.booked_seats[seat]
            booking.seats = []

            for seat in freed_seats:
                if bus.waitlist:
                    next_id = bus.waitlist.pop()
                    next_booking = self.bookings[next_id]
                    bus.booked_seats[seat] = next_id
                    next_booking.seats.append(seat)
                    next_booking.status = "CONFIRMED"

        booking.status = "CANCELLED"
        booking.refund = round(refund, 2)
        return round(refund, 2)

    def get_bus_summary(self, bus_id):
        if bus_id not in self.buses:
            raise KeyError(f"Bus {bus_id} not found")

        bus = self.buses[bus_id]
        bus_bookings = [b for b in self.bookings.values() if b.bus_id == bus_id]
        revenue = sum(b.fare - b.refund for b in bus_bookings)

        return {
            "bus_id": bus_id,
            "available_seats": len(bus.available_seats()),
            "booked_count": len(bus.booked_seats),
            "waitlist_count": len(bus.waitlist),
            "revenue": round(revenue, 2),
        }