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
    .card-box { background-color:#f7fafc; padding:15px; border-radius:5px; border-left:5px solid #2b6cb0; }
    </style>
""", unsafe_allow_html=True)

# Lokaly placed CSV inside the same folder
csv_path = 'All_Structured_Invoice_Data.csv'

@st.cache_data
def load_and_process_data(path):
    if not os.path.exists(path):
        return None
    df = pd.read_csv(path)
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
    df['Description'] = df['Description'].fillna('Unknown').astype(str).str.strip()
    df['Invoice Name'] = df['Invoice Name'].fillna('Unknown Customer').astype(str).str.strip()
    df['Transaction Date'] = pd.to_datetime(df['Transaction Date'], format='%d/%m/%Y', errors='coerce')
    df['Mobile'] = df['Mobile'].fillna('Not Available').astype(str)
    df['Address'] = df['Address'].fillna('Not Available').astype(str)
    
    # Advanced Segmentation Mapping
    def get_segment(desc):
        d = desc.lower()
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
    st.markdown('<div class="sub-header">New Store Strategy Engine & Lifetime Value (LTV) Optimization Panel</div>', unsafe_allow_html=True)
    
    # Sidebar Filter
    st.sidebar.header("🎯 Target Filters")
    all_customers = sorted(df_raw['Invoice Name'].unique())
    selected_customer = st.sidebar.selectbox("🙋‍♂️ Select Customer Profile", ["All Customers"] + all_customers)
    
    if selected_customer != "All Customers":
        df_filtered = df_raw[df_raw['Invoice Name'] == selected_customer]
    else:
        df_filtered = df_raw

    # KPI Scorecards
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="💰 Total Revenue Captured", value=f"₹{df_filtered['Amount'].sum():,.2f}")
    with col2:
        st.metric(label="📦 Total Orders Volume", value=f"{df_filtered.shape[0]:,}")
    with col3:
        st.metric(label="👥 Active Customer Base", value=f"{df_filtered['Invoice Name'].nunique():,}")
    with col4:
        avg_ticket = df_filtered['Amount'].sum() / df_filtered.shape[0] if df_filtered.shape[0] > 0 else 0
        st.metric(label="📊 Avg Order Value (AOV)", value=f"₹{avg_ticket:,.2f}")

    st.write("---")

    # Visual Charts
    left_chart_col, right_chart_col = st.columns(2)
    with left_chart_col:
        st.subheader("🍕 Revenue Share By Mapped Product Categories")
        category_revenue = df_filtered.groupby('Product_Category')['Amount'].sum().reset_index()
        fig_pie = px.pie(category_revenue, values='Amount', names='Product_Category', color_discrete_sequence=px.colors.qualitative.Prism, hole=0.4)
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with right_chart_col:
        st.subheader("🏆 Top 10 Customers Revenue Leaderboard")
        top_cust = df_filtered.groupby('Invoice Name')['Amount'].sum().sort_values(ascending=False).head(10).reset_index()
        fig_bar = px.bar(top_cust, x='Amount', y='Invoice Name', orientation='h', color='Amount', color_continuous_scale='Blugrn', text_auto=',.0f')
        fig_bar.update_layout(yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, use_container_width=True)

    st.write("---")

    # Data Matrix Table
    st.subheader("📊 Ultimate Customer Lifetime Value (LTV) Matrix Ledger")
    pivot_matrix = df_filtered.pivot_table(index='Invoice Name', columns='Product_Category', values='Amount', aggfunc='sum').fillna(0)
    pivot_matrix['Grand Total Value'] = pivot_matrix.sum(axis=1)
    pivot_matrix = pivot_matrix.sort_values(by='Grand Total Value', ascending=False)
    
    meta_data = df_filtered.groupby('Invoice Name').agg(
        Mobile_Number=('Mobile', lambda x: x.dropna().iloc[0] if not x.dropna().empty else 'Not Available'),
        Address=('Address', lambda x: x.dropna().iloc[0] if not x.dropna().empty else 'Not Available')
    )
    master_ledger = pivot_matrix.join(meta_data).reset_index()
    st.dataframe(master_ledger, use_container_width=True, hide_index=True)
