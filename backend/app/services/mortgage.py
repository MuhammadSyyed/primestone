def calculate_mortgage(
    property_price: float,
    amount_to_borrow: float,
    annual_interest_rate: float,
    years: int,
) -> dict:
    n = max(years, 1) * 12
    r = (annual_interest_rate / 100) / 12
    principal = max(amount_to_borrow, 0)

    if r == 0:
        repayment = principal / n if n else 0
    else:
        repayment = principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)

    interest_only = principal * r

    return {
        "monthly_payments": n,
        "monthly_repayment": round(repayment, 2),
        "monthly_interest_only": round(interest_only, 2),
        "disclaimer": (
            "These figures are a guide only and not a mortgage quotation. "
            "Your home may be repossessed if you do not keep up repayments on your mortgage."
        ),
    }
