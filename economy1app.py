import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# --- 1. DATA GENERATION (Replace this with real API calls) ---

# Generate synthetic data for demonstration purposes
def generate_economic_data():
    """
    Generates synthetic, time-series economic data for several countries,
    including GDP, Inflation, Unemployment, and Debt-to-GDP.
    """
    np.random.seed(42)
    
    # List of countries and years
    countries = ['United States', 'China', 'Germany', 'India', 'Brazil']
    years = pd.RangeIndex(start=2005, stop=2025, step=1)
    
    data = []
    
    for country in countries:
        # 1. GDP Growth (Real Annual %)
        base_gdp = np.random.uniform(1.0, 4.0)
        gdp_growth = np.clip(base_gdp + np.random.randn(len(years)) * 1.5, -5.0, 10.0)
        
        # 2. Inflation Rate (Annual %)
        base_inflation = np.random.uniform(1.5, 3.5)
        inflation_rate = np.clip(base_inflation + np.random.randn(len(years)) * 2.0, -1.0, 15.0)
        
        # 3. Unemployment Rate (Annual %) - Inversely correlated to GDP
        base_unemployment = np.random.uniform(4.0, 7.0)
        unemployment_rate = np.clip(base_unemployment - (gdp_growth - base_gdp) * 0.5 + np.random.randn(len(years)) * 0.8, 3.0, 15.0)
        
        # 4. Debt to GDP Ratio (Annual %) - Rising trend
        base_debt_to_gdp = np.random.uniform(50.0, 100.0)
        debt_to_gdp_ratio = np.clip(base_debt_to_gdp + np.cumsum(np.random.randn(len(years)) * 1.5 + 1.0), 40.0, 160.0)
        
        # Introduce a high inflation shock around 2022-2023 for realism
        if country in ['United States', 'Germany']:
            inflation_rate[17:19] += 4.0 # 2022, 2023
        if country == 'Brazil':
            inflation_rate[10:12] += 5.0 # Historical volatility
        
        for year, gdp, inflation, unemployment, debt_gdp in zip(years, gdp_growth, inflation_rate, unemployment_rate, debt_to_gdp_ratio):
            data.append({
                'Country': country,
                'Year': year,
                'GDP Growth (%)': round(gdp, 2),
                'Inflation Rate (%)': round(inflation, 2),
                'Unemployment Rate (%)': round(unemployment, 2),
                'Debt to GDP Ratio (%)': round(debt_gdp, 2)
            })

    df = pd.DataFrame(data)
    return df

# Load data into a cache to prevent reloading on every interaction
@st.cache_data
def load_data():
    return generate_economic_data()

df = load_data()
country_list = df['Country'].unique().tolist()
indicator_list = ['GDP Growth (%)', 'Inflation Rate (%)', 'Unemployment Rate (%)', 'Debt to GDP Ratio (%)']

# --- 2. LLM SIMULATION FOR INTERPRETATION (Replace with API call) ---

def get_economic_interpretation(country, data):
    """
    Simulates an LLM call to interpret the country's economic trends using all four indicators.
    """
    latest_gdp = data['GDP Growth (%)'].iloc[-1]
    latest_inflation = data['Inflation Rate (%)'].iloc[-1]
    latest_unemployment = data['Unemployment Rate (%)'].iloc[-1]
    latest_debt_gdp = data['Debt to GDP Ratio (%)'].iloc[-1]
    latest_year = data['Year'].max()
    
    # Simple rule-based interpretation for the placeholder
    gdp_status = "strong" if latest_gdp > 3.0 else "moderate" if latest_gdp > 1.5 else "weak or contracting"
    inflation_status = "high and concerning" if latest_inflation > 5.0 else "stable" if latest_inflation > 1.0 else "low"
    unemployment_status = "low and healthy" if latest_unemployment < 5.0 else "moderate" if latest_unemployment < 8.0 else "high and challenging"
    debt_status = "manageable" if latest_debt_gdp < 80.0 else "high and requires monitoring"

    interpretation = f"""
    ### Economic Summary for {country} ({latest_year})

    Based on the latest data, the economy of **{country}** is characterized by:

    - **GDP Growth ({latest_gdp}%)**: The growth is currently **{gdp_status}**. A {gdp_status} rate is often a sign of economic expansion, though it is {('above' if latest_gdp > data['GDP Growth (%)'].mean() else 'below')} the historical average of **{data['GDP Growth (%)'].mean():.2f}%**.
    
    - **Inflation Rate ({latest_inflation}%)**: Prices are increasing at a **{inflation_status}** pace. Controlling inflation is vital for maintaining the public's purchasing power.

    - **Unemployment Rate ({latest_unemployment}%)**: The labor market appears **{unemployment_status}**. Low unemployment typically suggests businesses are hiring, which usually supports economic growth.

    - **Debt to GDP Ratio ({latest_debt_gdp:.2f}%)**: The fiscal health, indicated by this ratio, is considered **{debt_status}**. This measure shows the country's total debt relative to its annual economic output.
    """
    return interpretation

# --- 3. STREAMLIT APP LAYOUT ---

st.set_page_config(
    page_title="Global Economic Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.title("🌍 Global Macroeconomic Tracker")
st.markdown("Analyze historical trends for four key macroeconomic indicators.")

# Sidebar for user input
with st.sidebar:
    st.header("Settings")
    
    selected_country = st.selectbox(
        "Select a Country for Analysis:",
        country_list,
        index=country_list.index('United States')
    )
    
    # New Multi-select for Chart Customization
    selected_indicators = st.multiselect(
        "Select Indicators to Plot:",
        indicator_list,
        default=indicator_list # Default to show all
    )

    st.info("💡 **Feature Implemented:** We've added **Unemployment Rate** and **Debt to GDP Ratio** for deeper analysis!")

# Filter data for the selected country
country_data = df[df['Country'] == selected_country]

# --- 4. DISPLAY KEY METRICS ---

st.header(f"Key Indicators for {selected_country}")

# Calculate key stats
latest_year = country_data['Year'].max()

# Use a dynamic approach to display metrics for all indicators
metric_data = {}
for indicator in indicator_list:
    latest = country_data[indicator].iloc[-1]
    average = country_data[indicator].mean()
    delta = latest - average
    metric_data[indicator] = {'latest': latest, 'avg': average, 'delta': delta}

# Create 4 columns for the metrics
cols = st.columns(4)

for i, indicator in enumerate(indicator_list):
    latest = metric_data[indicator]['latest']
    avg = metric_data[indicator]['avg']
    delta = metric_data[indicator]['delta']
    
    with cols[i]:
        st.metric(
            label=f"Latest {indicator} ({latest_year})",
            value=f"{latest:.2f}%",
            delta=f"{delta:.2f}% vs Avg"
        )

st.markdown("---")

# --- 5. CHART VISUALIZATION ---
st.header("Historical Trends (2005 - 2024)")

if selected_indicators:
    # Melt the DataFrame for easy Plotly charting of multiple lines
    df_melt = country_data.melt(
        id_vars=['Year'],
        value_vars=selected_indicators, # Only melt selected indicators
        var_name='Indicator',
        value_name='Rate'
    )

    # Define custom colors for better chart readability
    color_map = {
        'GDP Growth (%)': '#28A745',          # Green
        'Inflation Rate (%)': '#DC3545',      # Red
        'Unemployment Rate (%)': '#FFC107',   # Yellow/Orange
        'Debt to GDP Ratio (%)': '#007BFF'    # Blue
    }

    # Create an interactive line chart using Plotly
    fig = px.line(
        df_melt,
        x='Year',
        y='Rate',
        color='Indicator',
        title=f"Historical Trends for {', '.join(selected_indicators)} in {selected_country}",
        markers=True,
        color_discrete_map={k: v for k, v in color_map.items() if k in selected_indicators}
    )

    fig.update_layout(
        xaxis_title="Year",
        yaxis_title="Annual Percentage (%)",
        hovermode="x unified",
        legend_title="Economic Indicator",
        # Enhance appearance
        font=dict(family="Segoe UI", size=14),
    )

    fig.update_traces(marker=dict(size=8, opacity=0.8, line=dict(width=1, color='DarkSlateGrey')))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("Please select at least one indicator from the sidebar to view the chart.")


# --- 6. INTERPRETATION SECTION ---
st.header("Economic Interpretation")

# Get interpretation from the simulated LLM function
interpretation_text = get_economic_interpretation(selected_country, country_data)

with st.container(border=True):
    st.markdown(interpretation_text)

st.caption("Interpretation provided by simulated AI model based on the displayed data.")
