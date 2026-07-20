# dashboard/app.py

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta
import sys
import os

# Add src to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Page configuration
st.set_page_config(
    page_title="Ethiopia Financial Inclusion Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 1rem 0;
    }
    .sub-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #2c3e50;
        padding: 0.5rem 0;
    }
    .metric-card {
        background-color: #f8f9fa;
        border-radius: 10px;
        padding: 1.5rem;
        text-align: center;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #666;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# DATA LOADING
# ============================================================================

@st.cache_data
def load_data():
    """Load and cache data"""
    # Load enriched data
    df = pd.read_csv('data/processed/ethiopia_fi_enriched.csv')
    df['observation_date'] = pd.to_datetime(df['observation_date'])
    df['event_date'] = pd.to_datetime(df['event_date'])
    
    # Load forecast data
    # For demo, create forecast data
    forecast_data = create_forecast_data()
    
    return df, forecast_data

@st.cache_data
def create_forecast_data():
    """Create forecast data for dashboard"""
    dates = pd.date_range(start='2025-01-01', end='2027-12-31', freq='MS')
    
    # Generate base forecasts
    base_ownership = 49 + 1.5 * np.arange(len(dates)) / 12
    base_payment = 35 + 1.2 * np.arange(len(dates)) / 12
    base_mobile = 9.45 + 0.8 * np.arange(len(dates)) / 12
    
    # Add event impacts
    event_impacts = 2 * (1 - np.exp(-np.arange(len(dates)) / 12))
    
    scenarios = {
        'pessimistic': {
            'ownership': base_ownership + 0.5 * event_impacts,
            'payment': base_payment + 0.4 * event_impacts,
            'mobile': base_mobile + 0.3 * event_impacts
        },
        'base': {
            'ownership': base_ownership + 1.0 * event_impacts,
            'payment': base_payment + 0.8 * event_impacts,
            'mobile': base_mobile + 0.6 * event_impacts
        },
        'optimistic': {
            'ownership': base_ownership + 1.5 * event_impacts,
            'payment': base_payment + 1.2 * event_impacts,
            'mobile': base_mobile + 0.9 * event_impacts
        }
    }
    
    return {'dates': dates, 'scenarios': scenarios}

df, forecast_data = load_data()

# ============================================================================
# SIDEBAR
# ============================================================================

st.sidebar.title("📊 Navigation")
page = st.sidebar.radio(
    "Select Page",
    ["📈 Overview", "📉 Trends", "🔮 Forecasts", "📊 Insights"]
)

st.sidebar.markdown("---")
st.sidebar.info(
    """
    **About**
    This dashboard tracks Ethiopia's digital financial transformation 
    using time series methods. Data sources include Global Findex, 
    NBE, EthSwitch, and operator reports.
    """
)

# ============================================================================
# PAGE: OVERVIEW
# ============================================================================

if page == "📈 Overview":
    st.markdown('<div class="main-header">📈 Ethiopia Financial Inclusion Dashboard</div>', 
                unsafe_allow_html=True)
    st.markdown("*Tracking Ethiopia's Digital Financial Transformation*")
    
    st.markdown("---")
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">49%</div>
            <div class="metric-label">Account Ownership (2024)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">~35%</div>
            <div class="metric-label">Digital Payment Usage (2024)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">9.45%</div>
            <div class="metric-label">Mobile Money Accounts (2024)</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">54M+</div>
            <div class="metric-label">Telebirr Users</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Timeline chart
    st.markdown('<div class="sub-header">📅 Historical Timeline</div>', 
                unsafe_allow_html=True)
    
    # Get historical data for key indicators
    indicators = ['ACC_OWNERSHIP', 'USG_DIGITAL_PAYMENT', 'ACC_MM_ACCOUNT']
    indicator_names = {
        'ACC_OWNERSHIP': 'Account Ownership',
        'USG_DIGITAL_PAYMENT': 'Digital Payment Usage',
        'ACC_MM_ACCOUNT': 'Mobile Money Account'
    }
    
    fig = go.Figure()
    
    for indicator in indicators:
        data = df[(df['record_type'] == 'observation') & 
                  (df['indicator_code'] == indicator)].sort_values('observation_date')
        if len(data) > 0:
            fig.add_trace(go.Scatter(
                x=data['observation_date'],
                y=data['value_numeric'],
                mode='lines+markers',
                name=indicator_names.get(indicator, indicator),
                line=dict(width=3)
            ))
    
    fig.update_layout(
        title="Financial Inclusion Trends (2011-2024)",
        xaxis_title="Year",
        yaxis_title="Rate (%)",
        height=400,
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Event timeline
    st.markdown('<div class="sub-header">🗓️ Key Events</div>', 
                unsafe_allow_html=True)
    
    events = df[df['record_type'] == 'event'].sort_values('event_date')
    
    # Create event timeline
    fig = go.Figure()
    
    categories = events['category'].unique()
    colors = px.colors.qualitative.Plotly[:len(categories)]
    category_colors = dict(zip(categories, colors))
    
    for category in categories:
        cat_events = events[events['category'] == category]
        fig.add_trace(go.Scatter(
            x=cat_events['event_date'],
            y=[category] * len(cat_events),
            mode='markers',
            name=category,
            marker=dict(size=15, color=category_colors[category]),
            text=cat_events['event_name'],
            hovertemplate='<b>%{text}</b><br>%{x|%Y-%m-%d}<extra></extra>'
        ))
    
    fig.update_layout(
        title="Financial Inclusion Events Timeline",
        xaxis_title="Date",
        yaxis_title="Event Category",
        height=300,
        showlegend=True,
        hovermode='closest'
    )
    
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE: TRENDS
# ============================================================================

elif page == "📉 Trends":
    st.markdown('<div class="main-header">📉 Trends Analysis</div>', 
                unsafe_allow_html=True)
    
    # Indicator selector
    st.markdown('<div class="sub-header">Select Indicators to Analyze</div>', 
                unsafe_allow_html=True)
    
    indicator_codes = df[df['record_type'] == 'observation']['indicator_code'].unique()
    selected_indicators = st.multiselect(
        "Choose indicators:",
        options=indicator_codes,
        default=['ACC_OWNERSHIP', 'USG_DIGITAL_PAYMENT']
    )
    
    if selected_indicators:
        # Time range selector
        min_date = df['observation_date'].min()
        max_date = df['observation_date'].max()
        
        date_range = st.slider(
            "Select date range:",
            min_value=min_date,
            max_value=max_date,
            value=(min_date, max_date),
            format="YYYY-MM-DD"
        )
        
        # Filter data
        filtered_df = df[
            (df['record_type'] == 'observation') &
            (df['indicator_code'].isin(selected_indicators)) &
            (df['observation_date'] >= date_range[0]) &
            (df['observation_date'] <= date_range[1])
        ]
        
        # Create trend plot
        fig = go.Figure()
        
        for indicator in selected_indicators:
            data = filtered_df[filtered_df['indicator_code'] == indicator].sort_values('observation_date')
            if len(data) > 0:
                fig.add_trace(go.Scatter(
                    x=data['observation_date'],
                    y=data['value_numeric'],
                    mode='lines+markers',
                    name=indicator,
                    line=dict(width=3)
                ))
        
        fig.update_layout(
            title="Indicator Trends",
            xaxis_title="Date",
            yaxis_title="Value",
            height=500,
            hovermode='x unified',
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Correlation heatmap
        st.markdown('<div class="sub-header">📊 Correlation Matrix</div>', 
                    unsafe_allow_html=True)
        
        # Create pivot table for correlation
        pivot_data = filtered_df.pivot_table(
            index='observation_date',
            columns='indicator_code',
            values='value_numeric'
        )
        
        if len(pivot_data.columns) > 1:
            corr_matrix = pivot_data.corr()
            
            fig = go.Figure(data=go.Heatmap(
                z=corr_matrix.values,
                x=corr_matrix.columns,
                y=corr_matrix.index,
                colorscale='RdBu',
                zmid=0,
                text=corr_matrix.values.round(2),
                texttemplate='%{text}',
                textfont={"size": 10},
                hoverongaps=False
            ))
            
            fig.update_layout(
                title="Indicator Correlation Matrix",
                height=400,
                width=600
            )
            
            st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE: FORECASTS
# ============================================================================

elif page == "🔮 Forecasts":
    st.markdown('<div class="main-header">🔮 Forecasts 2025-2027</div>', 
                unsafe_allow_html=True)
    
    # Scenario selector
    scenario = st.selectbox(
        "Select Scenario:",
        options=['pessimistic', 'base', 'optimistic'],
        format_func=lambda x: {
            'pessimistic': 'Pessimistic (Slow Growth)',
            'base': 'Base (Current Trends)',
            'optimistic': 'Optimistic (Accelerated Growth)'
        }.get(x, x)
    )
    
    # Get forecast data
    dates = forecast_data['dates']
    scenario_data = forecast_data['scenarios'][scenario]
    
    # Create forecast plot
    fig = go.Figure()
    
    # Add historical data
    for indicator_code, name in [('ACC_OWNERSHIP', 'Account Ownership'),
                                 ('USG_DIGITAL_PAYMENT', 'Digital Payment'),
                                 ('ACC_MM_ACCOUNT', 'Mobile Money')]:
        hist_data = df[(df['record_type'] == 'observation') & 
                       (df['indicator_code'] == indicator_code)].sort_values('observation_date')
        if len(hist_data) > 0:
            fig.add_trace(go.Scatter(
                x=hist_data['observation_date'],
                y=hist_data['value_numeric'],
                mode='markers',
                name=f'{name} (Historical)',
                marker=dict(size=8)
            ))
    
    # Add forecast
    colors = {
        'pessimistic': '#d62728',
        'base': '#1f77b4',
        'optimistic': '#2ca02c'
    }
    
    indicator_map = {
        'ownership': 'Account Ownership',
        'payment': 'Digital Payment Usage',
        'mobile': 'Mobile Money Account'
    }
    
    for key, name in indicator_map.items():
        fig.add_trace(go.Scatter(
            x=dates,
            y=scenario_data[key],
            mode='lines',
            name=f'{name} ({scenario.title()})',
            line=dict(color=colors[scenario], width=3),
            line_shape='spline'
        ))
    
    # Add confidence interval (base scenario only)
    if scenario == 'base':
        for key, name in indicator_map.items():
            values = scenario_data[key]
            fig.add_trace(go.Scatter(
                x=dates,
                y=values + 3,
                mode='lines',
                name=f'{name} (Upper CI)',
                line=dict(width=0),
                showlegend=False
            ))
            fig.add_trace(go.Scatter(
                x=dates,
                y=values - 3,
                mode='lines',
                name=f'{name} (Lower CI)',
                line=dict(width=0),
                fillcolor='rgba(31, 119, 180, 0.2)',
                fill='tonexty',
                showlegend=False
            ))
    
    fig.update_layout(
        title=f"Financial Inclusion Forecast - {scenario.title()} Scenario",
        xaxis_title="Date",
        yaxis_title="Rate (%)",
        height=500,
        hovermode='x unified',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Forecast summary table
    st.markdown('<div class="sub-header">📊 Forecast Summary</div>', 
                unsafe_allow_html=True)
    
    # Create summary table
    summary_data = []
    for year in [2025, 2026, 2027]:
        for key, name in indicator_map.items():
            # Get value at June of each year
            target_date = pd.Timestamp(f'{year}-06-30')
            idx = (dates - target_date).abs().argsort()[0]
            value = scenario_data[key][idx]
            summary_data.append({
                'Indicator': name,
                'Year': year,
                'Forecast (%)': f'{value:.1f}%'
            })
    
    summary_df = pd.DataFrame(summary_data)
    summary_pivot = summary_df.pivot_table(
        index='Indicator',
        columns='Year',
        values='Forecast (%)'
    )
    
    st.dataframe(summary_pivot, use_container_width=True)
    
    # Progress toward targets
    st.markdown('<div class="sub-header">🎯 Progress Toward Targets</div>', 
                unsafe_allow_html=True)
    
    # Calculate progress toward 60% target
    target = 60
    current = 49
    target_year = 2027
    
    # Get forecast value for target year
    target_date = pd.Timestamp(f'{target_year}-06-30')
    idx = (dates - target_date).abs().argsort()[0]
    forecast_value = scenario_data['ownership'][idx]
    
    progress = (forecast_value - current) / (target - current) * 100
    progress = min(100, max(0, progress))
    
    # Create progress gauge
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=forecast_value,
        title={'text': f"Progress Toward {target}% Target ({target_year})"},
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {'range': [None, 65], 'tickwidth': 1, 'tickcolor': "darkblue"},
            'bar': {'color': "darkblue"},
            'bgcolor': "white",
            'borderwidth': 2,
            'bordercolor': "gray",
            'steps': [
                {'range': [0, 49], 'color': 'lightgray'},
                {'range': [49, forecast_value], 'color': 'lightblue'},
                {'range': [forecast_value, 60], 'color': 'lightgray'}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': target
            }
        }
    ))
    
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# PAGE: INSIGHTS
# ============================================================================

else:
    st.markdown('<div class="main-header">📊 Key Insights</div>', 
                unsafe_allow_html=True)
    
    insights = [
        {
            'title': '📈 Account Ownership Growth Slowing',
            'description': 'Account ownership growth dropped from 11pp (2017-2021) to 3pp (2021-2024)',
            'implication': 'Digital financial inclusion may be hitting saturation or other barriers',
            'evidence': 'Findex data shows 49% account ownership in 2024, up from 46% in 2021'
        },
        {
            'title': '📱 Mobile Money vs Account Ownership Gap',
            'description': 'Telebirr reached 54M+ users but account ownership only grew 3pp',
            'implication': 'Multiple accounts per person, inactive accounts, or measurement gaps exist',
            'evidence': 'Telebirr reported 54M users vs 49% account ownership rate'
        },
        {
            'title': '💳 Digital Payment Usage Lags',
            'description': 'Payment usage (~35%) lags behind account ownership (49%)',
            'implication': 'Significant opportunity to drive usage among account holders',
            'evidence': 'Findex 2024 shows ~35% made or received digital payments'
        },
        {
            'title': '🏗️ Infrastructure Enablers Improving',
            'description': 'Mobile penetration and internet usage are growing steadily',
            'implication': 'Continued infrastructure investment is critical for inclusion',
            'evidence': 'ITU data shows mobile subscriptions at ~60 per 100 people'
        },
        {
            'title': '🚀 Event Impact Correlations',
            'description': 'Events appear to correlate with inclusion acceleration',
            'implication': 'Product launches and policy changes drive measurable impact',
            'evidence': 'Telebirr launch (2021) and M-Pesa entry (2023) coincide with usage growth'
        }
    ]
    
    for insight in insights:
        with st.expander(insight['title'], expanded=True):
            st.markdown(f"**Description:** {insight['description']}")
            st.markdown(f"**Implication:** {insight['implication']}")
            st.markdown(f"**Evidence:** {insight['evidence']}")
            st.markdown("---")
    
    # Data quality assessment
    st.markdown('<div class="sub-header">📋 Data Quality Assessment</div>', 
                unsafe_allow_html=True)
    
    # Calculate data quality metrics
    confidence_counts = df['confidence'].value_counts()
    
    fig = go.Figure(data=[
        go.Bar(
            x=confidence_counts.index,
            y=confidence_counts.values,
            text=confidence_counts.values,
            textposition='auto',
            marker_color=['#2ca02c', '#ff7f0e', '#d62728']
        )
    ])
    
    fig.update_layout(
        title="Data Quality by Confidence Level",
        xaxis_title="Confidence Level",
        yaxis_title="Count",
        height=300,
        showlegend=False
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Data gaps
    st.markdown('<div class="sub-header">⚠️ Data Gaps Identified</div>', 
                unsafe_allow_html=True)
    
    gaps = [
        "Limited historical data points for digital payment usage",
        "No gender-disaggregated data available for Ethiopia",
        "Limited granularity in event impact measurement",
        "Sparse infrastructure data (4G coverage, agent density)",
        "No regional disaggregation of inclusion metrics"
    ]
    
    for gap in gaps:
        st.markdown(f"- {gap}")