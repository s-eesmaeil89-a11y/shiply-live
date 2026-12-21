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


def calculate_profit_margin(product_cost, selling_price, shipping_cost, cod_fee):
    if product_cost < 0 or selling_price < 0 or shipping_cost < 0 or cod_fee < 0:
        raise ValueError("Values cannot be negative.")
    net_profit = selling_price - (product_cost + shipping_cost + cod_fee)
    margin_percent = (net_profit / selling_price * 100) if selling_price > 0 else 0.0
    return {
        "net_profit": round(net_profit, 2),
        "margin_percent": round(margin_percent, 2),
    }


if __name__ == "__main__":
    vw = calculate_volumetric_weight(50, 40, 30)
    cw = get_chargeable_weight(10.0, vw)
    sc = calculate_shipping_cost(cw, base_rate=20.0, per_kg_rate=5.0, zone_multiplier=1.2)
    cf = calculate_cod_fee(order_value=500.0, cod_rate=0.02, min_fee=10.0, fixed_fee=5.0)
    pm = calculate_profit_margin(product_cost=200.0, selling_price=500.0, shipping_cost=sc, cod_fee=cf)

    print("Volumetric weight:", vw)
    print("Chargeable weight:", cw)
    print("Shipping cost:", sc)
    print("COD fee:", cf)
    print("Profit margin:", pm)