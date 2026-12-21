
# Import functions from Eman's calculations file

from calculations import (
    calculate_volumetric_weight,
    get_chargeable_weight,
    calculate_shipping_cost,
    calculate_cod_fee
)


# FUNCTION 1: Evaluate one shipping carrier

def evaluate_carrier(shipment, carrier):

    # Calculate volumetric weight
    volumetric_weight = calculate_volumetric_weight(
        shipment["length"],
        shipment["width"],
        shipment["height"]
    )

    # Calculate chargeable weight
    chargeable_weight = get_chargeable_weight(
        shipment["actual_weight"],
        volumetric_weight
    )

    # Calculate shipping cost
    shipping_cost = calculate_shipping_cost(
        chargeable_weight,
        carrier["base_rate"],
        carrier["per_kg_rate"],
        carrier.get("zone_multiplier", 1.0)
    )

    # Calculate COD fee
    cod_fee = calculate_cod_fee(
        shipment["order_value"],
        carrier["cod_rate"],
        carrier.get("min_fee", 0.0),
        carrier.get("fixed_fee", 0.0)
    )

    # Calculate total cost
    total_cost = shipping_cost + cod_fee

    # Calculate net profit
    net_profit = (
        shipment["selling_price"]
        - shipment["product_cost"]
        - total_cost
    )

    # Calculate profit margin
    if shipment["selling_price"] > 0:
        profit_margin = (
            net_profit / shipment["selling_price"]
        ) * 100
    else:
        profit_margin = 0.0

    # Create offer dictionary
    offer = {
        "carrier_name": carrier["name"],
        "cost": round(total_cost, 2),
        "shipping_cost": shipping_cost,
        "cod_fee": cod_fee,
        "delivery_days": carrier["delivery_days"],
        "volumetric_weight": volumetric_weight,
        "chargeable_weight": chargeable_weight,
        "net_profit": round(net_profit, 2),
        "profit_margin": round(profit_margin, 2)
    }

    return offer


# FUNCTION 2: Compare all carriers

def compare_all_carriers(shipment, carriers):

    offers = []

    for carrier in carriers:
        offer = evaluate_carrier(shipment, carrier)
        offers.append(offer)

    return offers


# FUNCTION 3: Sort offers by cost or speed

def sort_offers_by_cost_or_speed(offers, sort_by="cost"):

    if sort_by not in ("cost", "speed"):
        raise ValueError("sort_by must be 'cost' or 'speed'.")

    if sort_by == "cost":
        sorted_offers = sorted(
            offers,
            key=lambda offer: offer["cost"]
        )
    else:
        sorted_offers = sorted(
            offers,
            key=lambda offer: offer["delivery_days"]
        )

    return sorted_offers


# FUNCTION 4: Search for the best options

def search_best_options(offers, max_budget=None, max_days=None):

    if max_budget is None and max_days is None:
        return offers.copy()

    if max_budget is not None and max_budget < 0:
        raise ValueError("Maximum budget cannot be negative.")

    if max_days is not None and max_days < 0:
        raise ValueError("Maximum delivery days cannot be negative.")

    filtered_offers = []

    for offer in offers:

        budget_ok = (
            max_budget is None
            or offer["cost"] <= max_budget
        )

        days_ok = (
            max_days is None
            or offer["delivery_days"] <= max_days
        )

        if budget_ok and days_ok:
            filtered_offers.append(offer)

    return filtered_offers


# FUNCTION 5: Select the recommended carrier

def select_recommended_carrier(offers, strategy="balanced"):

    if not offers:
        raise ValueError("No carrier offers are available.")

    if strategy not in ("cheapest", "fastest", "balanced"):
        raise ValueError(
            "Strategy must be 'cheapest', 'fastest', or 'balanced'."
        )

    if strategy == "cheapest":

        recommended = min(
            offers,
            key=lambda offer: (
                offer["cost"],
                offer["delivery_days"]
            )
        )

    elif strategy == "fastest":

        recommended = min(
            offers,
            key=lambda offer: (
                offer["delivery_days"],
                offer["cost"]
            )
        )

    else:

        costs = [offer["cost"] for offer in offers]
        days = [offer["delivery_days"] for offer in offers]

        min_cost = min(costs)
        max_cost = max(costs)

        min_days = min(days)
        max_days = max(days)

        def balanced_score(offer):

            if max_cost == min_cost:
                cost_score = 0
            else:
                cost_score = (
                    (offer["cost"] - min_cost)
                    / (max_cost - min_cost)
                )

            if max_days == min_days:
                speed_score = 0
            else:
                speed_score = (
                    (offer["delivery_days"] - min_days)
                    / (max_days - min_days)
                )

            return (cost_score + speed_score) / 2

        recommended = min(
            offers,
            key=balanced_score
        )

    return recommended
