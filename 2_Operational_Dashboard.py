import streamlit as st
import pandas as pd
import plotly.express as px
from data_loader import load_data  # Import our loading function

st.set_page_config(page_title="Operational Dashboard", layout="wide")
st.title("📊 Operational Dashboard")

# Load the master dataframe
df = load_data()

if df.empty or df is None:
    st.warning("Data could not be loaded. Please check file paths and formats in the 'data/' folder.")
else:
    # 1. Sidebar Filters (Interactivity) 
    st.sidebar.header("Master Filters")

    # Filter by Product Category
    categories = st.sidebar.multiselect(
        "Select Product Category:",
        options=df['Product_Category'].unique(),
        default=df['Product_Category'].unique()
    )

    # Filter by Priority
    priorities = st.sidebar.multiselect(
        "Select Order Priority:",
        options=df['Priority'].unique(),
        default=df['Priority'].unique()
    )

    # Filter data based on selections
    df_filtered = df.query(
        "Product_Category == @categories & Priority == @priorities"
    )

    # 2. Key Metrics (KPIs) 
    st.header("Key Performance Indicators")
    
    total_orders = df_filtered.shape[0]
    delay_rate = (df_filtered['is_delayed'].mean()) * 100
    avg_cost = df_filtered['total_cost'].mean()
    avg_rating = df_filtered['Customer_Rating'].mean()

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Orders", f"{total_orders:,}")
    col2.metric("Delay Rate", f"{delay_rate:.2f}%")
    col3.metric("Avg. Cost per Order", f"₹{avg_cost:,.2f}") 
    col4.metric("Avg. Customer Rating", f"{avg_rating:.1f} ★")

    st.markdown("---")

    # 3. Visualizations (4+ types) 
    st.header("Data Analysis & Visualizations")

    col_viz1, col_viz2 = st.columns(2)

    with col_viz1:
        # Chart 1: Bar Chart (Cost by Product Category)
        st.subheader("Total Cost by Product Category")
        cost_by_cat = df_filtered.groupby('Product_Category')['total_cost'].sum().reset_index()
        fig_bar = px.bar(cost_by_cat, x='Product_Category', y='total_cost', 
                         title="Total Cost by Product Category",
                         color='Product_Category',
                         labels={'total_cost': 'Total Cost (INR)', 'Product_Category': 'Product Category'})
        st.plotly_chart(fig_bar, use_container_width=True)

        # Chart 2: Line Chart (Delays Over Time)
        st.subheader("Delivery Delays Over Time")
        delays_over_time = df_filtered.groupby(df_filtered['Order_Date'].dt.to_period('M'))['is_delayed'].mean().reset_index()
        delays_over_time['Order_Date'] = delays_over_time['Order_Date'].dt.to_timestamp()
        delays_over_time['is_delayed'] *= 100  # Show as percentage
        
        fig_line = px.line(delays_over_time, x='Order_Date', y='is_delayed', 
                           title="Monthly Delay Rate (%)",
                           markers=True, labels={'is_delayed': 'Delay Rate (%)', 'Order_Date': 'Month'})
        st.plotly_chart(fig_line, use_container_width=True)

    with col_viz2:
        # Chart 3: Scatter Plot (Cost vs. Distance)
        st.subheader("Cost vs. Distance (by Carrier)")
        fig_scatter = px.scatter(df_filtered, x='Distance_KM', y='total_cost',
                                 color='Carrier', hover_data=['Order_ID'],
                                 title="Cost vs. Distance Analysis",
                                 labels={'Distance_KM': 'Distance (km)', 'total_cost': 'Total Cost (INR)'})
        st.plotly_chart(fig_scatter, use_container_width=True)
        
        # Chart 4: Pie Chart (Order Priority Breakdown)
        st.subheader("Order Priority Breakdown")
        priority_counts = df_filtered['Priority'].value_counts().reset_index()
        priority_counts.columns = ['Priority', 'count']
        fig_pie = px.pie(priority_counts, names='Priority', values='count', 
                         title="Order Priority Distribution",
                         color='Priority',
                         color_discrete_map={'Express':'red', 'Standard':'blue', 'Economy':'green'})
        st.plotly_chart(fig_pie, use_container_width=True)

    # 4. Data Download 
    st.markdown("---")
    st.header("Filtered Data Explorer")
    st.dataframe(df_filtered)
    
    @st.cache_data
    def convert_df_to_csv(df):
        return df.to_csv(index=False).encode('utf-8')

    csv = convert_df_to_csv(df_filtered)
    st.download_button(
        label="Download Filtered Data as CSV",
        data=csv,
        file_name="filtered_logistics_data.csv",
        mime="text/csv",
    )