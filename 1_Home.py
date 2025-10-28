import streamlit as st

st.title("🚚 NexGen Logistics Innovation Challenge")

st.header("Project: The Predictive Delivery Optimizer")
st.write("""
Welcome to the dashboard for the NexGen Logistics Innovation Challenge. 
This application is designed to tackle critical business challenges by transforming
our operations from reactive to predictive.
""")

st.subheader("The Challenge")
st.markdown("""
- **Delivery Performance Issues:** A significant number of orders face delays.
- **Operational Inefficiencies:** Routes, carrier assignments, and costs are not optimized.
- **Cost Pressures:** High fuel, labor, and maintenance costs are impacting profitability.
- **Goal:** Transform from **reactive to predictive operations** and **reduce costs by 15-20%**.
""")

st.subheader("Our Solution")
st.markdown("""
This tool provides a two-pronged approach:

1.  **Operational Dashboard:** A high-level, interactive dashboard to analyze KPIs, identify cost 
    leakage, and understand performance bottlenecks.
2.  **Delay Predictor:** A machine learning model that predicts the risk of delay for 
    a new order, allowing us to take corrective action *before* the delay happens.
""")

# Use the local image path
st.image("assets/home_page.jpg", 
         caption="Next-Gen Logistics with AI and Automation", 
         use_container_width=True)
