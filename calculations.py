
def calculate_volumetric_weight(length, width, height, divisor=5000):
    if length <= 0 or width <= 0 or height <= 0:
        raise ValueError("Dimensions must be greater than zero.")

    if divisor <= 0:
        raise ValueError("Divisor must be greater than zero.")

    return round((length * width * height) / divisor, 2)


def get_chargeable_weight(actual_weight, volumetric_weight):
    if actual_weight <= 0 or volumetric_weight <= 0:
        raise ValueError("Weights must be greater than zero.")

    return max(actual_weight, volumetric_weight)


def calculate_shipping_cost(chargeable_weight, base_rate, per_kg_rate, zone_multiplier=1.0):
    if chargeable_weight <= 0:
        raise ValueError("Chargeable weight must be greater than zero.")

    if base_rate < 0 or per_kg_rate < 0 or zone_multiplier <= 0:
        raise ValueError("Rates must be non-negative and multiplier greater than zero.")

    return round((base_rate + chargeable_weight * per_kg_rate) * zone_multiplier, 2)


def calculate_cod_fee(order_value, cod_rate, min_fee=0.0, fixed_fee=0.0):
    if order_value < 0:
        raise ValueError("Order value cannot be negative.")

    if cod_rate < 0 or min_fee < 0 or fixed_fee < 0:
        raise ValueError("Fees and rates cannot be negative.")

    percentage_fee = order_value * cod_rate

    return round(max(percentage_fee, min_fee) + fixed_fee, 2)
