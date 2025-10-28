import streamlit as st
import pandas as pd
from data_loader import load_data
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import OneHotEncoder
from sklearn.metrics import accuracy_score
import numpy as np
import warnings

st.set_page_config(page_title="Delay Predictor", layout="wide")
st.title("🤖 Predictive Delivery Optimizer")

# Suppress specific warnings from sklearn
warnings.filterwarnings('ignore', category=UserWarning, module='sklearn')

# Load data
df = load_data()

# 1. Model Training 
# We cache the model to avoid retraining on every interaction
@st.cache_resource
def train_model():
    if df.empty or df is None:
        st.error("Cannot train model: Data is empty.")
        return None, None, None, None, 0, None

    features = [
        'Distance_KM', 'Traffic_Delay_Hours', 'Weather_Impact',
        'Priority', 'Product_Category', 'Carrier', 'Origin',
        'Customer_Segment'
    ]
    target = 'is_delayed'
    
    # Ensure all features exist
    available_features = [col for col in features if col in df.columns]
    if len(available_features) != len(features):
        missing_cols = set(features) - set(df.columns)
        st.warning(f"Warning: Missing feature columns, model will be less accurate: {missing_cols}")
    
    # Drop rows where target or key features might be missing
    df_clean = df.dropna(subset=available_features + [target])

    if df_clean.empty:
        st.error("Could not train model: No clean data available after dropping NaNs.")
        return None, None, None, None, 0, None

    X = df_clean[available_features]
    y = df_clean[target]

    # Split data
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Preprocessing: One-Hot Encode categorical features
    categorical_features = X.select_dtypes(include=['object', 'category']).columns
    numeric_features = X.select_dtypes(include=np.number).columns

    encoder = OneHotEncoder(handle_unknown='ignore', sparse_output=False)
    
    # Create empty dataframes for cases where there are no numeric/cat features
    X_train_encoded_df = pd.DataFrame(index=X_train.index)
    X_test_encoded_df = pd.DataFrame(index=X_test.index)
    
    if not categorical_features.empty:
        X_train_encoded = encoder.fit_transform(X_train[categorical_features])
        X_train_encoded_df = pd.DataFrame(X_train_encoded, index=X_train.index, columns=encoder.get_feature_names_out(categorical_features))
        
        X_test_encoded = encoder.transform(X_test[categorical_features])
        X_test_encoded_df = pd.DataFrame(X_test_encoded, index=X_test.index, columns=encoder.get_feature_names_out(categorical_features))
    
    # Combine with numeric features
    X_train_final = pd.concat([X_train[numeric_features], X_train_encoded_df], axis=1)
    X_test_final = pd.concat([X_test[numeric_features], X_test_encoded_df], axis=1)

    # Train Model
    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced')
    model.fit(X_train_final, y_train)

    # Evaluate
    y_pred = model.predict(X_test_final)
    accuracy = accuracy_score(y_test, y_pred)

    return model, encoder, numeric_features, categorical_features, accuracy, X_train_final.columns

# Train or load cached model
try:
    model, encoder, num_cols, cat_cols, accuracy, encoded_cols = train_model()
    if model:
        st.success(f"Model trained successfully! Test Accuracy: **{accuracy*100:.2f}%**")
    else:
        st.error("Model could not be trained. Please check data files.")
except Exception as e:
    st.error(f"An error occurred during model training:")
    st.exception(e)
    model = None

st.markdown("---")

# 2. Prediction Interface 
st.header("Predict Delay for a New Order")
st.write("Enter the details of an order to predict its delay risk.")

if model and not df.empty:
    col1, col2 = st.columns(2)
    user_inputs = {}
    
    with col1:
        st.subheader("Route & Environment")
        # Use corrected column names
        user_inputs['Distance_KM'] = st.number_input("Distance (km)", min_value=1.0, max_value=5000.0, value=100.0)
        user_inputs['Traffic_Delay_Hours'] = st.number_input("Est. Traffic Delays (hours)", min_value=0.0, max_value=24.0, value=1.0)
        user_inputs['Weather_Impact'] = st.selectbox("Weather Impact", options=df['Weather_Impact'].unique())
        user_inputs['Origin'] = st.selectbox("Origin Warehouse", options=df['Origin'].unique())

    with col2:
        st.subheader("Order Details")
        # Use corrected column names
        user_inputs['Priority'] = st.selectbox("Priority Level", options=df['Priority'].unique())
        user_inputs['Product_Category'] = st.selectbox("Product Category", options=df['Product_Category'].unique())
        user_inputs['Carrier'] = st.selectbox("Carrier", options=df['Carrier'].unique())
        user_inputs['Customer_Segment'] = st.selectbox("Customer Segment", options=df['Customer_Segment'].unique())

    if st.button("🚀 Predict Delay Risk", use_container_width=True):
        input_df = pd.DataFrame([user_inputs])
        
        # Separate numeric and categorical data from input
        input_num = input_df[num_cols]
        input_cat = input_df[cat_cols]

        # Apply the same OneHotEncoding
        input_cat_encoded_df = pd.DataFrame(index=[0])
        if not cat_cols.empty:
            input_cat_encoded = encoder.transform(input_cat)
            input_cat_encoded_df = pd.DataFrame(input_cat_encoded, columns=encoder.get_feature_names_out(cat_cols))
        
        # Combine
        input_final = pd.concat([input_num.reset_index(drop=True), input_cat_encoded_df], axis=1)
        
        # Re-order columns to match model's training
        input_final = input_final.reindex(columns=encoded_cols, fill_value=0)

        # Make prediction
        prediction = model.predict(input_final)[0]
        probability = model.predict_proba(input_final)[0]

        if prediction == 1:
            delay_prob = probability[1]
            st.error(f"**Prediction: HIGH RISK of Delay** (Probability: {delay_prob*100:.2f}%)")
            st.warning("**Suggested Action:** Consider upgrading to an Express carrier or re-routing.")
        else:
            on_time_prob = probability[0]
            st.success(f"**Prediction: Likely On-Time** (Probability: {on_time_prob*100:.2f}%)")
            st.info("**Suggested Action:** Proceed with standard logistics plan.")
else:
    st.warning("Prediction interface is unavailable. Check data and model training status.")