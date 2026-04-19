import streamlit as st

st.title("Manual Tools")

st.markdown("### Quick EV / Outcome Calculator")

price = st.number_input("Entry price", value=29.0, step=0.1)
exit_price = st.number_input("Exit price", value=30.0, step=0.1)
qty = st.number_input("Quantity", value=1000, step=100)

pnl = (exit_price - price) * qty

st.metric("Raw PnL", f"{pnl:,.2f}")

st.markdown("### Notes")
st.write(
    "Use this page for quick manual-side scenario checks, not as a full optimiser."
)
