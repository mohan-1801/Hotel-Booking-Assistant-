from utils.booking_utils import create_booking_record, append_booking

record = create_booking_record(
    name="John Doe",
    phone="9876543210",
    email="john@example.com",
    state="Tamil Nadu",
    district="Salem",
    hotel="Royal Inn",
    room_type="Deluxe",
    nights=2,
    price_total=3500
)

append_booking(record, "data/bookings.csv")
