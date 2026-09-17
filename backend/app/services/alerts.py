from app.models import Property, PropertyAlert


def property_matches_alert(prop: Property, alert: PropertyAlert) -> bool:
    if not alert.active:
        return False
    if alert.intent == "buy" and prop.listing_type != "sale":
        return False
    if alert.intent == "rent" and prop.listing_type != "rent":
        return False
    if alert.max_price is not None and prop.price > alert.max_price:
        return False
    if prop.bedrooms < alert.min_bedrooms:
        return False
    if alert.property_type and alert.property_type != "All":
        if prop.property_type != alert.property_type:
            return False
    if alert.garden and not prop.garden:
        return False
    if alert.parking and not prop.parking:
        return False
    return True


def matching_properties(properties: list[Property], alert: PropertyAlert) -> list[Property]:
    return [p for p in properties if property_matches_alert(p, alert)]
