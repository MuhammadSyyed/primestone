TYPE_BASE = {
    "House": 280000,
    "Flat/Apartment": 180000,
    "Bungalow": 320000,
    "Land": 150000,
    "Commercial": 400000,
    "Residential": 250000,
}

RENT_MONTHLY_BASE = {
    "House": 1200,
    "Flat/Apartment": 850,
    "Bungalow": 1100,
    "Land": 500,
    "Commercial": 2500,
    "Residential": 1000,
}

AREA_MULTIPLIER = {
    "M25": 1.0,
    "M8": 0.92,
    "M9": 0.88,
    "M24": 0.95,
    "default": 0.9,
}


def estimate_value(
    property_type: str,
    bedrooms: int,
    listing_type: str = "sale",
    postcode_area: str | None = "M25",
) -> dict:
    area = (postcode_area or "default").upper()[:3] if postcode_area else "default"
    mult = AREA_MULTIPLIER.get(area, AREA_MULTIPLIER["default"])
    beds = max(bedrooms, 1)

    if listing_type == "rent":
        base = RENT_MONTHLY_BASE.get(property_type, 1000)
        mid = base * mult * (1 + (beds - 1) * 0.12)
    else:
        base = TYPE_BASE.get(property_type, 250000)
        mid = base * mult * (1 + (beds - 1) * 0.15)

    mid = round(mid / 50) * 50
    low = round(mid * 0.92 / 50) * 50
    high = round(mid * 1.08 / 50) * 50

    return {
        "estimated_low": float(low),
        "estimated_mid": float(mid),
        "estimated_high": float(high),
        "currency": "GBP",
        "disclaimer": (
            "This is an instant online estimate only and not a formal market appraisal. "
            "Contact us for a free professional valuation."
        ),
    }
