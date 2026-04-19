import streamlit as st

st.set_page_config(
    page_title="Sorora Lab",
    page_icon="??",
    layout="wide"
)

st.title("Sorora Lab")
st.subheader("Research and strategy tooling for the Sorora IMC team")

c1, c2, c3, c4 = st.columns(4)
c1.metric("MC Engine", "Ready")
c2.metric("Dashboard", "Live")
c3.metric("Strategy Compare", "Live")
c4.metric("Path Inspector", "Live")

st.markdown("""
### Modules
- **MC Report**  
  Run calibrated Monte Carlo stress tests and inspect equity curves.

- **Strategy Compare**  
  Compare multiple strategy families side by side.

- **Path Inspector**  
  Drill into a single simulated run.

- **Manual Tools**  
  Lightweight helper tools for manual-side scenario checking.

### Team workspaces
- Oisin
- Kyan
- Oliver
- Chris
- Extra
""")

st.success("Sorora Lab is now set up as a real internal research dashboard.")
