import streamlit as st

st.set_page_config(
    page_title="Sorora Lab",
    page_icon="??",
    layout="wide"
)

st.title("Sorora Lab")
st.subheader("IMC research and strategy tooling")

st.markdown("""
Welcome to the Sorora internal research dashboard.

Use the sidebar to navigate between:
- MC Report
- Strategy Compare
- Path Inspector
- Manual Tools
""")

st.info("This is the initial dashboard shell. We will wire in the MC engine next.")
