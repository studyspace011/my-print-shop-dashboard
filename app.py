import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np
import os

# Page configuration for rich wider display
st.set_page_config(page_title="Print Business Intelligence Hub", layout="wide", initial_sidebar_state="expanded")

# Custom Styling for Premium Look
st.markdown("""
    <style>
    .main-header { font-size:32px; font-weight:bold; color:#1a365d; margin-bottom:5px; }
    .sub-header { font-size:16px; color:#4a5568; margin-bottom:25px; }
    .stMetric { background-color: #f8fafc; padding: 15px; border-radius: 10px; border: 1px solid #e2e8f0; }
    </style>
""", unsafe_allow_html=True)

csv_path = 'All_Structured_Invoice_Data.csv'

@st.cache_data
def load_and_process_data(path):
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    
    # Clean & Convert Data Types
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce').fillna(1)
    df['Size 1'] = pd.to_numeric(df['Size 1'], errors='coerce').fillna(0)
    df['Size 2'] = pd.to_numeric(df['Size 2'], errors='coerce').fillna(0)
    df['Rate'] = pd.to_numeric(df['Rate'], errors='coerce').fillna(0)
    
    df['Description'] = df['Description'].fillna('Unknown').astype(str).str.strip()
    df['Invoice Name'] = df['Invoice Name'].fillna('Unknown Customer').astype(str).str.strip()
    df['Transaction Date'] = pd.to_datetime(df['Transaction Date'], format='%d/%m/%Y', errors='coerce')
    df['Month_Year'] = df['Transaction Date'].dt.to_period('M').astype(str)
    
    df['Mobile'] = df['Mobile'].fillna('Not Available').astype(str)
    df['Address'] = df['Address'].fillna('Not Available').astype(str)
    df['Email ID'] = df['Email ID'].fillna('Not Available').astype(str)
    
    # 📏 Feature Engineering: Calculate Total Square Feet
    df['Total_SqFt'] = df['Size 1'] * df['Size 2'] * df['Quantity']
    
    # Advanced Segmentation Mapping
    def get_segment(desc):
        d = desc.lower()
        if 'due' in d: return 'Outstanding Due'
        digital_kw = ['digital', '300 gsm', '300gsm', 'sticker', 'transparent', 'plastic sticker', '200 mic', 'plastic sheet']
        if any(k in d for k in digital_kw): return 'Digital Media'
        elif 'semi' in d: return 'Semi Flex'
        elif 'star' in d: return 'Star Flex'
        elif 'backlit' in d or 'back light' in d: return 'Backlit Flex'
        elif 'oneway' in d or 'one way' in d: return 'Oneway Vision'
        elif 'vinyl' in d: return 'Vinyl Sheet'
        elif 'flex' in d: return 'Normal Flex'
        else: return 'Other Signage'
        
    df['Product_Category'] = df['Description'].apply(get_segment)
    return df

df_raw = load_and_process_data(csv_path)

if df_raw is None:
    st.error(f"❌ Master CSV file nahi mili! Kripya check karein ki '{csv_path}' file aapke code ke sath hi moujood hai.")
else:
    st.markdown('<div class="main-header">🚀 NEXT-GEN PRINT SHOP ANALYTICS DASHBOARD</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Advanced Business Intelligence & Print Operation Strategy Panel</div>', unsafe_allow_html=True)
    
    # --- SIDEBAR FILTERS ---
    st.sidebar.header("🎯 Target Filters")
    
    # Address/City Filter
    all_cities = sorted(df_raw['Address'].unique())
    selected_city = st.sidebar.selectbox("📍 Filter by Location/City", ["All Locations"] + all_cities)
    
    if selected_city != "All Locations":
        df_filtered = df_raw[df_raw['Address'] == selected_city]
    else:
        df_filtered = df_raw
        
    # Customer Profile Filter
    all_customers = sorted(df_filtered['Invoice Name'].unique())
    selected_customer = st.sidebar.selectbox("🙋‍♂️ Select Customer Profile", ["All Customers"] + all_customers)
    
    if selected_customer != "All Customers":
        df_filtered = df_filtered[df_filtered['Invoice Name'] == selected_customer]

    # --- KPI SCORECARDS ---
    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.metric(label="💰 Total Revenue Captured", value=f"₹{df_filtered['Amount'].sum():,.2f}")
    with col2:
        st.metric(label="📦 Total Quantity Ordered", value=f"{int(df_filtered['Quantity'].sum()):,}")
    with col3:
        st.metric(label="📐 Total Area Printed (Sq.Ft)", value=f"{df_filtered['Total_SqFt'].sum():,.2f} sqft")
    with col4:
        avg_ticket = df_filtered['Amount'].sum() / df_filtered.shape[0] if df_filtered.shape[0] > 0 else 0
        st.metric(label="📊 Avg Order Value (AOV)", value=f"₹{avg_ticket:,.2f}")
    with col5:
        due_amount = df_filtered[df_filtered['Product_Category'] == 'Outstanding Due']['Amount'].sum()
        st.metric(label="🔴 Total Due Tracked", value=f"₹{due_amount:,.2f}")

    st.write("---")

    # --- VISUAL CHARTS (SECTION 1) ---
    left_chart_col, right_chart_col = st.columns(2)
    with left_chart_col:
        st.subheader("🍕 Revenue Share By Mapped Product Categories")
        category_revenue = df_filtered.groupby('Product_Category')['Amount'].sum().reset_index()
        fig_pie = px.pie(category_revenue, values='Amount', names='Product_Category', color_discrete_sequence=px.colors.qualitative.Prism, hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with right_chart_col:
        st.subheader("🏆 Top Customers Revenue Leaderboard")
        top_cust = df_filtered.groupby('Invoice Name')['Amount'].sum().sort_values(ascending=False).head(10).reset_index()
        fig_bar = px.bar(top_cust, x='Amount', y='Invoice Name', orientation='h', color='Amount', color_continuous_scale='Blugrn', text_auto=',.0f')
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    st.write("---")

    # --- VISUAL CHARTS (SECTION 2 - NEW!) ---
    trend_col, rate_col = st.columns(2)
    with trend_col:
        st.subheader("📈 Monthly Revenue Trend")
        # Growth Trend Analysis
        trend_df = df_filtered.groupby('Month_Year')['Amount'].sum().reset_index().sort_values('Month_Year')
        fig_trend = px.line(trend_df, x='Month_Year', y='Amount', markers=True, line_shape='spline', labels={'Amount': 'Revenue (₹)', 'Month_Year': 'Month'})
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with rate_col:
        st.subheader("💎 Average Printing Rate (per Unit/SqFt) Analysis")
        # Filters out Dues for clear pricing analysis
        rate_df = df_filtered[df_filtered['Rate'] > 0].groupby('Product_Category')['Rate'].mean().reset_index()
        fig_rate = px.bar(rate_df, x='Product_Category', y='Rate', color='Product_Category', text_auto='.2f', title="Avg Market Rate charged")
        st.plotly_chart(fig_rate, use_container_width=True)

    st.write("---")

    # --- ADVANCED CUSTOMER LEDGER ---
    st.subheader("📊 Ultimate Customer Lifetime Value (LTV) Matrix Ledger")
    
    # Pivot for category wise distribution
    pivot_matrix = df_filtered.pivot_table(index='Invoice Name', columns='Product_Category', values='Amount', aggfunc='sum').fillna(0)
    pivot_matrix['Grand Total Value'] = pivot_matrix.sum(axis=1)
    pivot_matrix = pivot_matrix.sort_values(by='Grand Total Value', ascending=False)
    
    # Meta data extraction including Email and Address
    meta_data = df_filtered.groupby('Invoice Name').agg(
        Mobile_Number=('Mobile', lambda x: x.dropna().iloc[0] if not x.dropna().empty else 'Not Available'),
        Location=('Address', lambda x: x.dropna().iloc[0] if not x.dropna().empty else 'Not Available'),
        Email_ID=('Email ID', lambda x: x.dropna().iloc[0] if not x.dropna().empty else 'Not Available'),
        Total_SqFt_Ordered=('Total_SqFt', 'sum')
    )
    
    master_ledger = pivot_matrix.join(meta_data).reset_index()
    
    # Reordering columns for better look
    st.dataframe(master_ledger, use_container_width=True, hide_index=True)
