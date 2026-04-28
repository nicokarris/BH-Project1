import streamlit as st
import pandas as pd

st.set_page_config(page_title="DCF Valuation App", layout="wide")

st.title("📊 DCF Valuation App")

# Sidebar Inputs
st.sidebar.header("Assumptions")

revenue = st.sidebar.number_input("Current Revenue ($M)", value=1000.0)
growth_rate = st.sidebar.number_input("Revenue Growth Rate (%)", value=5.0) / 100
ebit_margin = st.sidebar.number_input("EBIT Margin (%)", value=20.0) / 100
tax_rate = st.sidebar.number_input("Tax Rate (%)", value=21.0) / 100
capex_pct = st.sidebar.number_input("CapEx (% of Revenue)", value=5.0) / 100
wc_pct = st.sidebar.number_input("Change in WC (% of Revenue)", value=2.0) / 100
discount_rate = st.sidebar.number_input("Discount Rate (WACC %)", value=10.0) / 100
terminal_growth = st.sidebar.number_input("Terminal Growth Rate (%)", value=2.5) / 100
years = st.sidebar.slider("Projection Years", 3, 10, 5)

shares = st.sidebar.number_input("Shares Outstanding (M)", value=100.0)
net_debt = st.sidebar.number_input("Net Debt ($M)", value=500.0)

# -----------------------------
# DCF CALCULATIONS
# -----------------------------
revenues = []
fcfs = []

rev = revenue

for i in range(years):
    rev *= (1 + growth_rate)
    ebit = rev * ebit_margin
    nopat = ebit * (1 - tax_rate)
    capex = rev * capex_pct
    wc = rev * wc_pct
    
    fcf = nopat - capex - wc
    
    revenues.append(rev)
    fcfs.append(fcf)

# Terminal Value
terminal_value = fcfs[-1] * (1 + terminal_growth) / (discount_rate - terminal_growth)

# Discounting
discounted_fcfs = []
for i, fcf in enumerate(fcfs):
    discounted_fcfs.append(fcf / ((1 + discount_rate) ** (i + 1)))

discounted_terminal = terminal_value / ((1 + discount_rate) ** years)

enterprise_value = sum(discounted_fcfs) + discounted_terminal
equity_value = enterprise_value - net_debt
value_per_share = equity_value / shares

# -----------------------------
# RESULTS
# -----------------------------
st.header("📈 Valuation Results")

col1, col2, col3 = st.columns(3)

col1.metric("Enterprise Value ($M)", f"{enterprise_value:,.2f}")
col2.metric("Equity Value ($M)", f"{equity_value:,.2f}")
col3.metric("Value per Share ($)", f"{value_per_share:,.2f}")

# -----------------------------
# WACC INTERPRETATION
# -----------------------------
st.header("🧠 WACC Risk Interpretation")

def interpret_wacc(wacc):
    if wacc < 0.07:
        return "Low Risk", "🟢", "Very stable company (predictable cash flows). Valuation may be inflated due to low discounting."
    elif 0.07 <= wacc < 0.10:
        return "Moderate Risk", "🟡", "Typical for established companies. Assumptions are generally reasonable."
    elif 0.10 <= wacc < 0.13:
        return "Elevated Risk", "🟠", "Higher uncertainty. Investors demand higher returns, lowering valuation."
    else:
        return "High Risk", "🔴", "Risky company or aggressive assumptions. Valuation is very sensitive to changes."

risk_level, color, explanation = interpret_wacc(discount_rate)

st.subheader(f"{color} {risk_level}")
st.write(explanation)

# Sensitivity warning
if discount_rate > 0.12:
    st.warning("Your valuation is very sensitive to WACC. Small changes can significantly impact results.")
elif discount_rate < 0.08:
    st.info("Low WACC increases valuation. Be cautious—this assumes strong stability and low risk.")

# -----------------------------
# TERMINAL VALUE INSIGHT
# -----------------------------
st.header("📉 Terminal Value Insight")

tv_percentage = discounted_terminal / enterprise_value

st.write(f"Terminal value contributes **{tv_percentage:.1%}** of total valuation.")

if tv_percentage > 0.75:
    st.warning("A large portion of value comes from terminal assumptions. This increases uncertainty.")
elif tv_percentage < 0.5:
    st.success("More value is driven by near-term cash flows, which are generally more reliable.")

# -----------------------------
# PROJECTION TABLE
# -----------------------------
st.header("📊 Projection Table")

df = pd.DataFrame({
    "Year": list(range(1, years + 1)),
    "Revenue ($M)": revenues,
    "FCF ($M)": fcfs,
    "Discounted FCF ($M)": discounted_fcfs
})

st.dataframe(df, use_container_width=True)

# -----------------------------
# CHART
# -----------------------------
st.header("📈 Growth Visualization")

chart_df = df.set_index("Year")[["Revenue ($M)", "FCF ($M)"]]
st.line_chart(chart_df)
