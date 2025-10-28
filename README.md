NexGen Logistics: Predictive Delivery Optimizer

This document presents a project submission, developed in response to the Logistics Innovation Challenge. The artifact constitutes an interactive, multi-page web application, architected utilizing the Streamlit framework. Its designated purpose is to facilitate the operational transition of NexGen Logistics from a reactive operational paradigm to one of predictive capability, a shift enabled through the comprehensive analysis of performance data and the prognostication of delivery schedule deviations.

Problem Statement

NexGen Logistics is presently confronted with several critical operational challenges that impede optimal performance:

Deficiencies in Delivery Performance: Characterized by inconsistent adherence to scheduled delivery timelines.

Sub-optimal Operational Efficiencies: Stemming from an insufficient understanding of key cost drivers and performance bottlenecks.

Significant Cost Pressures: Manifesting as elevated operational expenditures that adversely affect fiscal profitability.

Divergence from Strategic Objectives: Specifically, the corporate mandate to transition from reactive to predictive operations and to realize a 15-20% reduction in operational costs.

Solution: A 3-Page Analytics Tool

A multi-page Streamlit application has been developed to directly mitigate the aforementioned challenges. The application's architecture is organized into three discrete, functional sections:

1. Home

A primary landing page, which delineates the project's business context, articulates the specific challenge, and provides an overview of the proposed solution.

2. Operational Dashboard

An interactive dashboard utility, engineered for high-level data analysis and exploratory investigation.

Key Performance Indicators (KPIs): The system monitors and displays metrics including, but not limited to, Total Orders, Delay Rate (as a percentage), Average Cost per Order (denominated in INR), and Mean Customer Rating.

Interactive Filtering Capabilities: Affords management personnel the ability to conduct granular data examination by filtering datasets based on Product Category and Order Priority via a custom-themed sidebar interface.

Core Data Visualizations: A suite of graphical representations is provided:

Cost Analysis: Visualizations that identify the primary product categories contributing to aggregate costs.

Temporal Delay Trends: Chronological tracking of monthly delay rates to discern seasonal or systemic operational patterns.

Cost-Distance Correlation: A scatter plot analysis designed to reveal carrier-specific efficiencies and identify cost-related outliers.

Order Priority Distribution: A visualization to elucidate the composition of demand based on priority levels.

Data Export Functionality: An implemented feature enabling the download of filtered data subsets in CSV format for supplementary, external analysis.

3. Delay Predictor

This section integrates a Random Forest machine learning model, which has been enhanced via feature engineering and hyperparameter optimization to improve prognostic accuracy, for the purpose of forecasting delivery-associated risks.

Prognostic Model: The underlying model is trained on a corpus of historical data, encompassing all seven provided datasets, to discern patterns indicative of potential delays.

Prediction Interface: An interface is provided wherein an analyst may input relevant parameters for a nascent order (e.g., distance, carrier, product classification, meteorological impact).

Actionable Prognostication: The system subsequently outputs a discrete prediction ("Likely On-Time" or "HIGH RISK of Delay") accompanied by a quantitative probability score. This output is intended to empower proactive, corrective measures, such as the modification of carrier assignment or delivery priority, antecedent to dispatch.

Technical Stack

Python: Employed as the core programming language for backend logic and data manipulation.

Streamlit: Utilized for the construction of the interactive web application and its multi-page architecture.

Pandas: Leveraged for all data ingestion, cleansing, transformation, and feature engineering tasks.

Plotly Express: Implemented for the generation of interactive, publication-quality data visualizations.

Scikit-learn: The foundational library used for the implementation and evaluation of the RandomForestClassifier machine learning model.

HTML/CSS: Applied for the custom styling of sidebar components and other user interface elements.

Application Execution Protocol

Verification of the local environment is required to confirm the presence of Python and the pip package manager.

The project repository must be cloned to the local machine.

All seven requisite CSV data files (e.g., orders.csv, delivery_performance.csv) must be populated within the data/ directory.

Optionally, a designated image file (home_page.jpg) may be placed within the assets/ directory for visual customization.

The necessary package dependencies, as defined in requirements.txt, must be installed within the active Python environment. This is accomplished by executing the following command:

pip install -r requirements.txt



The Streamlit application is to be initiated by executing the subsequent command from the terminal:

streamlit run your_app.py



Upon execution, the application will automatically launch in the system's default web browser, redirect to the designated "Home" page, and dynamically conceal the primary "your_app" navigation link from the sidebar interface.