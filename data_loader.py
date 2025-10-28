import streamlit as st
import pandas as pd
import os
import numpy as np # Import numpy for inf handling

# Define the file paths
DATA_DIR = "data"
ORDERS_FILE = os.path.join(DATA_DIR, "orders.csv")
PERFORMANCE_FILE = os.path.join(DATA_DIR, "delivery_performance.csv")
ROUTES_FILE = os.path.join(DATA_DIR, "routes_distance.csv")
COST_FILE = os.path.join(DATA_DIR, "cost_breakdown.csv")

@st.cache_data
def load_data():
    """
    Loads, cleans, and merges all 4 primary datasets.
    Handles missing data as required.
    Creates derived metrics based on actual file columns.
    """
    try:
        # Load all datasets
        orders = pd.read_csv(ORDERS_FILE)
        performance = pd.read_csv(PERFORMANCE_FILE)
        routes = pd.read_csv(ROUTES_FILE)
        costs = pd.read_csv(COST_FILE)

        # --- Handle Missing Data (Mandatory Requirement) ---
        
        # routes: Fill missing numeric values with median
        for col in ['Distance_KM', 'Fuel_Consumption_L', 'Toll_Charges_INR', 'Traffic_Delay_Minutes']:
            if col in routes.columns:
                median_val = routes[col].median()
                routes[col] = routes[col].fillna(median_val)
        # Fill missing categorical weather with 'None'
        if 'Weather_Impact' in routes.columns:
            routes['Weather_Impact'] = routes['Weather_Impact'].fillna('None')

        # performance: Fill missing ratings with median, issues with 'Perfect'
        if 'Customer_Rating' in performance.columns:
            performance['Customer_Rating'] = performance['Customer_Rating'].fillna(performance['Customer_Rating'].median())
        if 'Quality_Issue' in performance.columns:
            performance['Quality_Issue'] = performance['Quality_Issue'].fillna('Perfect')
        
        # costs: Fill missing numeric values with median
        cost_cols_to_fill = ['Fuel_Cost', 'Labor_Cost', 'Vehicle_Maintenance', 'Insurance', 'Packaging_Cost', 'Technology_Platform_Fee', 'Other_Overhead']
        for col in cost_cols_to_fill:
            if col in costs.columns:
                median_val = costs[col].median()
                costs[col] = costs[col].fillna(median_val)

        # --- Merge Datasets ---
        # Use the correct merge key 'Order_ID'
        df = orders.merge(performance, on="Order_ID", how="left")
        df = df.merge(routes, on="Order_ID", how="left")
        df = df.merge(costs, on="Order_ID", how="left")

        # --- Create Derived Metrics (Mandatory Requirement) ---
        
        # 1. Convert date column
        df['Order_Date'] = pd.to_datetime(df['Order_Date'])

        # 2. Is Delayed? (Using Days, not Dates)
        # Handle potential NaNs from 'left' merge before comparison
        df['Actual_Delivery_Days'] = df['Actual_Delivery_Days'].fillna(0)
        df['Promised_Delivery_Days'] = df['Promised_Delivery_Days'].fillna(0)
        df['is_delayed'] = (df['Actual_Delivery_Days'] > df['Promised_Delivery_Days']).astype(int)

        # 3. Delivery Time (in days)
        # This is already present as 'Actual_Delivery_Days'
        df['delivery_time_days'] = df['Actual_Delivery_Days']

        # 4. Total Cost
        # Use the correct cost column names
        cost_cols = ['Fuel_Cost', 'Labor_Cost', 'Vehicle_Maintenance', 'Insurance', 'Packaging_Cost', 'Technology_Platform_Fee', 'Other_Overhead']
        existing_cost_cols = [col for col in cost_cols if col in df.columns]
        df['total_cost'] = df[existing_cost_cols].sum(axis=1)

        # 5. Cost per KM
        # Use correct 'Distance_KM' column
        if 'Distance_KM' in df.columns:
            df['cost_per_km'] = df['total_cost'] / df['Distance_KM']
            # Handle division by zero or NaN
            df['cost_per_km'] = df['cost_per_km'].fillna(0).replace([np.inf, -np.inf], 0)
        
        # 6. On-Time-In-Full (OTIF)
        # Use correct 'Quality_Issue' column
        if 'Quality_Issue' in df.columns:
            df['otif'] = ((df['is_delayed'] == 0) & (df['Quality_Issue'] == 'Perfect')).astype(int)

        # 7. Convert Traffic Delay Minutes to Hours for ML
        if 'Traffic_Delay_Minutes' in df.columns:
            df['Traffic_Delay_Hours'] = df['Traffic_Delay_Minutes'] / 60
        else:
            df['Traffic_Delay_Hours'] = 0 # Ensure column exists

        # Extract time features
        df['order_month'] = df['Order_Date'].dt.month_name()
        df['order_day_of_week'] = df['Order_Date'].dt.day_name()

        # --- NEW FEATURES FOR ACCURACY (FEATURE ENGINEERING) ---
        
        # 1. Route Name
        if 'Origin' in df.columns and 'Destination' in df.columns:
            df['route_name'] = df['Origin'] + '-' + df['Destination']
        
        # 2. Is International?
        international_cities = ['Singapore', 'Dubai', 'Hong Kong', 'Bangkok']
        if 'Destination' in df.columns:
            df['is_international'] = df['Destination'].isin(international_cities).astype(int)
        
        # 3. Value per KM
        if 'Order_Value_INR' in df.columns and 'Distance_KM' in df.columns:
            df['value_per_km'] = df['Order_Value_INR'] / df['Distance_KM']
            df['value_per_km'] = df['value_per_km'].fillna(0).replace([np.inf, -np.inf], 0)
        # --- END OF NEW FEATURES ---

        return df

    except FileNotFoundError as e:
        st.error(f"Error: {e}. Make sure all CSV files are in the 'data/' folder.")
        return pd.DataFrame()
    except Exception as e:
        st.error(f"An unexpected error occurred in load_data: {e}")
        st.exception(e) # Print the full traceback
        return pd.DataFrame()
