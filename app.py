import streamlit as st
import pandas as pd
from datetime import datetime, timedelta

st.set_page_config(page_title="Multi-Plant Balancing Agent", layout="wide")

st.title("🏭 Multi-Plant Production Balancing Agent (Prototype)")
st.caption("Network-level decision support for production rebalancing")

# -----------------------------
# MOCK DATA (replace later with real ERP/MES feeds)
# -----------------------------

plants = ["Plant A", "Plant B", "Plant C"]

orders = pd.DataFrame([
    {"order_id": "O1001", "qty": 500, "due_days": 2, "tier": "A", "plant": "Plant A"},
    {"order_id": "O1002", "qty": 1200, "due_days": 5, "tier": "B", "plant": "Plant B"},
    {"order_id": "O1003", "qty": 800, "due_days": 1, "tier": "A", "plant": "Plant C"},
    {"order_id": "O1004", "qty": 1500, "due_days": 7, "tier": "C", "plant": "Plant A"},
])

capacity = {
    "Plant A": 60,
    "Plant B": 85,
    "Plant C": 40
}

materials = {
    "Plant A": "OK",
    "Plant B": "LOW",
    "Plant C": "OK"
}

tooling = {
    "Plant A": True,
    "Plant B": True,
    "Plant C": False
}

# -----------------------------
# DISRUPTION SIMULATION
# -----------------------------

st.sidebar.header("⚠️ Disruption Simulator")

event = st.sidebar.selectbox(
    "Trigger Event",
    ["None", "Equipment Breakdown (Plant B)", "Material Shortage (Plant B)", "Quality Hold (Plant C)"]
)

triggered = event != "None"

# -----------------------------
# SIMPLE REBALANCING LOGIC
# -----------------------------

def score_option(order):
    if order["tier"] == "A":
        return 3
    elif order["tier"] == "B":
        return 2
    return 1


def generate_rebalance():
    results = []

    for _, order in orders.iterrows():
        from_plant = order["plant"]

        # pick alternate plant
        candidates = [p for p in plants if p != from_plant]

        for to_plant in candidates:
            if materials[to_plant] == "LOW":
                continue
            if not tooling[to_plant]:
                continue

            delay = 0
            if capacity[to_plant] < 50:
                delay = 2

            freight = abs(plants.index(from_plant) - plants.index(to_plant)) * 120

            results.append({
                "order_id": order["order_id"],
                "from": from_plant,
                "to": to_plant,
                "transfer_date": (datetime.today() + timedelta(days=1)).date(),
                "impact_days": delay,
                "freight_cost": freight,
                "tier": order["tier"]
            })

    return pd.DataFrame(results)


if triggered:
    st.error(f"🚨 Active Disruption: {event}")
    st.write("Generating rebalancing options across network...")

    df = generate_rebalance()

    if not df.empty:
        st.subheader("📊 Rebalancing Recommendation Table")
        st.dataframe(df)

        st.subheader("💰 Freight Cost Impact")
        st.write(f"Estimated total freight cost: ${df['freight_cost'].sum()}")

        st.subheader("📞 Customer Communication Priority")

        priority = df.sort_values(by=["tier", "impact_days"], ascending=[True, False])
        st.dataframe(priority[["order_id", "tier", "impact_days"]])

    else:
        st.warning("No valid rebalancing options found under current constraints.")
else:
    st.success("System stable — no disruptions detected.")
    st.write(orders)