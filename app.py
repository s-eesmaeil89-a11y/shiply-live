import csv
import io
import json
import streamlit as st

from calculations import (
    calculate_volumetric_weight,
    get_chargeable_weight,
)
from carrier_evaluation import (
    compare_all_carriers,
    search_best_options,
    select_recommended_carrier,
    sort_offers_by_cost_or_speed,
)
from io_and_reports import (
    build_comparison_report,
    validate_shipment_input,
)

SAMPLE_CARRIERS = [
    {
        "name": "Aramex",
        "base_rate": 30.0,
        "per_kg_rate": 6.0,
        "delivery_days": 2,
        "cod_rate": 0.020,
        "min_fee": 10.0,
        "fixed_fee": 5.0,
    },
    {
        "name": "Bosta",
        "base_rate": 20.0,
        "per_kg_rate": 5.0,
        "delivery_days": 3,
        "cod_rate": 0.015,
        "min_fee": 8.0,
        "fixed_fee": 3.0,
    },
    {
        "name": "Egypt Post",
        "base_rate": 15.0,
        "per_kg_rate": 3.5,
        "delivery_days": 6,
        "cod_rate": 0.010,
        "min_fee": 5.0,
        "fixed_fee": 2.0,
    },
    {
        "name": "DHL Express",
        "base_rate": 60.0,
        "per_kg_rate": 9.0,
        "delivery_days": 1,
        "cod_rate": 0.025,
        "min_fee": 15.0,
        "fixed_fee": 10.0,
    },
]


def _to_float_or_none(text):
    text = str(text).strip()
    if text == "":
        return None
    return float(text)


def prepare_carriers(carriers, overrides):
    prepared = []
    for carrier in carriers:
        c = dict(carrier)
        for k, v in overrides.items():
            if v is not None:
                c[k] = v
        prepared.append(c)
    return prepared


def parse_uploaded_carriers(uploaded_file):
    raw = uploaded_file.getvalue().decode("utf-8", errors="replace").strip()
    if not raw:
        return []
    if uploaded_file.name.lower().endswith(".json"):
        data = json.loads(raw)
        if isinstance(data, dict):
            data = [data]
        return [r for r in data if isinstance(r, dict) and "base_rate" in r]
    reader = csv.DictReader(io.StringIO(raw))
    carriers = []
    for row in reader:
        if "base_rate" in row and row["base_rate"]:
            item = dict(row)
            for num_key in ("base_rate", "per_kg_rate", "cod_rate", "min_fee", "fixed_fee"):
                if num_key in item and item[num_key] != "":
                    item[num_key] = float(item[num_key])
            if "delivery_days" in item and item["delivery_days"] != "":
                item["delivery_days"] = int(float(item["delivery_days"]))
            carriers.append(item)
    return carriers


st.set_page_config(
    page_title="ShipCrush | Carrier Comparison",
    page_icon="🎀",
    layout="wide",
)

st.markdown(
    """
    <style>
        .stApp {
            background: linear-gradient(180deg, #FFF7FB 0%, #F6F1FF 100%);
        }
        .hero-banner {
            background: linear-gradient(135deg, #FF5CA8 0%, #9B6BFF 100%);
            color: #FFFFFF;
            padding: 22px 26px;
            border-radius: 24px;
            box-shadow: 0 12px 30px rgba(155, 107, 255, 0.18);
            margin-bottom: 18px;
        }
        .hero-banner h1 {
            margin: 0 0 6px 0;
            font-size: 1.9rem;
            font-weight: 800;
        }
        .hero-banner p {
            margin: 0;
            opacity: 0.95;
            font-size: 1rem;
        }
        .pick-card {
            background: #FFFFFF;
            border: 2px solid #FF8EC4;
            border-radius: 22px;
            padding: 18px 22px;
            box-shadow: 0 10px 24px rgba(255, 92, 168, 0.12);
            margin: 12px 0 18px 0;
        }
        .pill {
            display: inline-block;
            background: #FFE6F2;
            color: #C2186B;
            padding: 4px 12px;
            border-radius: 999px;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 8px;
        }
        div.stButton > button[kind="primary"] {
            background: linear-gradient(90deg, #FF5CA8, #9B6BFF);
            color: white;
            border: none;
            border-radius: 14px;
            padding: 0.6rem 1.2rem;
            font-weight: 700;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

if "carriers" not in st.session_state:
    st.session_state.carriers = list(SAMPLE_CARRIERS)
    st.session_state.carrier_source = "sample data"

st.markdown(
    """
    <div class="hero-banner">
        <div class="pill">GEN Z SHIPPING STUDIO</div>
        <h1>ShipCrush - Carrier Comparison</h1>
        <p>Enter box dimensions, pick your vibe, and find the best carrier for profit.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("### Carriers & Files")
    st.caption(f"Source: **{st.session_state.carrier_source}** ({len(st.session_state.carriers)} carriers)")
    uploaded = st.file_uploader("Upload carriers file (JSON / CSV)", type=["json", "csv"])
    if uploaded is not None:
        try:
            loaded = parse_uploaded_carriers(uploaded)
            if loaded:
                st.session_state.carriers = loaded
                st.session_state.carrier_source = uploaded.name
                st.success(f"Loaded {len(loaded)} carrier(s).")
            else:
                st.warning("No valid carriers found (base_rate required).")
        except Exception as exc:
            st.error(f"Failed to read file: {exc}")

    if st.button("Reset to sample carriers"):
        st.session_state.carriers = list(SAMPLE_CARRIERS)
        st.session_state.carrier_source = "sample data"
        st.rerun()

    st.divider()
    st.markdown("### Overrides (optional)")
    zone_txt = st.text_input("Zone multiplier", value="1.0")
    cod_rate_txt = st.text_input("COD rate (e.g. 0.02)", value="")
    min_fee_txt = st.text_input("COD min fee", value="")
    fixed_fee_txt = st.text_input("COD fixed fee", value="")

tab_box, tab_vibe = st.tabs(["Box & Order", "Filter & Vibe"])

with tab_box:
    c1, c2, c3 = st.columns(3)
    with c1:
        length = st.number_input("Length (cm)", min_value=0.0, value=30.0)
        width = st.number_input("Width (cm)", min_value=0.0, value=20.0)
        height = st.number_input("Height (cm)", min_value=0.0, value=15.0)
    with c2:
        actual_weight = st.number_input("Actual weight (kg)", min_value=0.0, value=2.5)
        divisor = st.number_input("Volumetric divisor", min_value=1.0, value=5000.0)
        destination = st.text_input("Destination city", value="Cairo")
    with c3:
        product_cost = st.number_input("Product cost", min_value=0.0, value=200.0)
        selling_price = st.number_input("Selling price", min_value=0.0, value=350.0)
        order_value_txt = st.text_input("Order value COD (blank = selling price)", value="")

    payment_method = st.radio("Payment method", ["cod", "prepaid"], horizontal=True)

with tab_vibe:
    f1, f2, f3, f4 = st.columns(4)
    with f1:
        max_budget_txt = st.text_input("Max budget", value="")
    with f2:
        max_days_txt = st.text_input("Max days", value="")
    with f3:
        sort_by = st.radio("Sort by", ["cost", "speed"], horizontal=True)
    with f4:
        strategy = st.radio("Strategy", ["balanced", "cheapest", "fastest"], horizontal=True)

st.write("")
b1, b2 = st.columns([1, 4])
validate_clicked = b1.button("Validate input")
compare_clicked = b2.button("Compare carriers", type="primary")

try:
    overrides = {
        "zone_multiplier": _to_float_or_none(zone_txt),
        "cod_rate": _to_float_or_none(cod_rate_txt),
        "min_fee": _to_float_or_none(min_fee_txt),
        "fixed_fee": _to_float_or_none(fixed_fee_txt),
    }
    max_budget = _to_float_or_none(max_budget_txt)
    max_days_val = _to_float_or_none(max_days_txt)
    max_days = int(max_days_val) if max_days_val is not None else None
    order_value = _to_float_or_none(order_value_txt)
    if order_value is None:
        order_value = float(selling_price)
except ValueError as exc:
    st.error(f"Invalid number: {exc}")
    st.stop()

shipment = {
    "length": float(length),
    "width": float(width),
    "height": float(height),
    "actual_weight": float(actual_weight),
    "divisor": float(divisor),
    "product_cost": float(product_cost),
    "selling_price": float(selling_price),
    "order_value": float(order_value),
    "destination": destination.strip(),
    "payment_method": payment_method,
    "zone_multiplier": overrides["zone_multiplier"] or 1.0,
}

if validate_clicked:
    res = validate_shipment_input(shipment)
    is_valid, errs = (res[0], list(res[1] or [])) if isinstance(res, tuple) else (bool(res), [])
    if is_valid and not errs:
        st.success("All shipment inputs are valid.")
    else:
        st.error("Validation errors:\n- " + "\n- ".join(str(e) for e in errs))

if compare_clicked:
    res = validate_shipment_input(shipment)
    is_valid, errs = (res[0], list(res[1] or [])) if isinstance(res, tuple) else (bool(res), [])
    if not is_valid or errs:
        st.error("Fix validation errors first:\n- " + "\n- ".join(str(e) for e in errs))
        st.stop()

    carriers = prepare_carriers(st.session_state.carriers, overrides)
    all_offers = compare_all_carriers(shipment, carriers)
    filtered = search_best_options(all_offers, max_budget, max_days)
    shown = sort_offers_by_cost_or_speed(filtered, sort_by)
    recommended = select_recommended_carrier(shown, strategy) if shown else None

    vw = calculate_volumetric_weight(
        shipment["length"], shipment["width"], shipment["height"], shipment["divisor"]
    )
    cw = get_chargeable_weight(shipment["actual_weight"], vw)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Volumetric wt", f"{vw:.2f} kg")
    m2.metric("Chargeable wt", f"{cw:.2f} kg")
    m3.metric("Top Pick", recommended.get("carrier_name", "—") if recommended else "—")
    m4.metric("Net Profit", f"{recommended.get('net_profit', 0):.2f}" if recommended else "—")

    if recommended:
        st.markdown(
            f"""
            <div class="pick-card">
                <div class="pill">MAIN CHARACTER PICK ({strategy})</div>
                <h3 style="margin:0 0 6px 0;">{recommended.get("carrier_name", "—")}</h3>
                <p style="margin:0; color:#555;">
                    Delivery: <b>{recommended.get("delivery_days", "—")}</b> days ·
                    Total cost: <b>{recommended.get("cost", 0):.2f}</b> ·
                    Net profit: <b>{recommended.get("net_profit", 0):.2f}</b>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Comparison Table")
    if shown:
        st.dataframe(shown, use_container_width=True)
        report = build_comparison_report(shipment, shown, recommended)
        st.markdown("### Report")
        st.code(report, language="text")
        st.download_button(
            "Download report (.txt)",
            data=report,
            file_name="comparison_report.txt",
            mime="text/plain",
        )
    else:
        st.warning("No carrier matches the current filters.")
