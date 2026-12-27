import uuid


def book_hotel(city, hotel_name, nights):

    if type(nights) is not int or nights < 1:
        raise ValueError("Nights must be a positive integer.")

    return {
        "booking_id": str(uuid.uuid4())[:8],
        "city": city,
        "hotel_name": hotel_name,
        "nights": nights,
        "status": "confirmed",
        "simulated": True
    }


def cancel_booking(booking_id):

    return {
        "booking_id": booking_id,
        "status": "cancelled",
        "simulated": True
    }