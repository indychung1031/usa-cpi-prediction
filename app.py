
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from core.scraper import CPIScraper
from core.utils import normalize_weights
from core.model import CPIModel
from datetime import datetime

# Page configuration
st.set_page_config(page_title="CPI Prediction Simulation", layout="wide")


# Initialize scraper
@st.cache_resource
def get_cpi_scraper_v2_CLEVELAND():
    return CPIScraper()

scraper = get_cpi_scraper_v2_CLEVELAND()

# Load Scraped Indicator Data (Current Values)
if 'data' not in st.session_state:
    with st.spinner('Fetching latest market data...'):
        st.session_state['data'] = scraper.fetch_all_data()

data = st.session_state['data']


# Sidebar - Settings & Weights
st.sidebar.title("Configuration")

# Refresh Data Button
if st.sidebar.button("🔄 Refresh Data", help="Clear cache and reload all data"):
    st.cache_resource.clear()
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.rerun()

# We will always fetch 10 years to keep the chart range buttons (1-10) functional.
st.session_state['history_years'] = 10


st.sidebar.header("Prediction Weights (Total: 100%)")

# Initialize weights if not present
default_weights = {'w_cleveland': 40, 'w_manheim': 15, 'w_energy': 15, 'w_rent': 20, 'w_ism': 10}
for k, v in default_weights.items():
    if k not in st.session_state:
        st.session_state[k] = v

def update_weights(changed_key):
    keys = list(default_weights.keys())
    current_weights = {k: st.session_state[k] for k in keys}
    new_val = st.session_state[changed_key]
    if new_val < 0: st.session_state[changed_key] = 0.0
    if new_val > 100: st.session_state[changed_key] = 100.0
    updated_weights = normalize_weights(current_weights, changed_key)
    for k, v in updated_weights.items():
        st.session_state[k] = v


# Reset Button (Must be before sliders to avoid session state locking)
if st.sidebar.button("Reset Weights"):
    for k, v in default_weights.items():
        st.session_state[k] = v
    st.rerun()

# Sliders
w_cleveland = st.sidebar.slider(f"Cleveland Fed (Nowcast) [{st.session_state['w_cleveland']:.1f}%]", 0.0, 100.0, key='w_cleveland', on_change=update_weights, args=('w_cleveland',))
w_manheim = st.sidebar.slider(f"Manheim (Used Cars) [{st.session_state['w_manheim']:.1f}%]", 0.0, 100.0, key='w_manheim', on_change=update_weights, args=('w_manheim',))
w_energy = st.sidebar.slider(f"Energy (Gas/Oil) [{st.session_state['w_energy']:.1f}%]", 0.0, 100.0, key='w_energy', on_change=update_weights, args=('w_energy',))
w_rent = st.sidebar.slider(f"Shelter (Rent/ZORI) [{st.session_state['w_rent']:.1f}%]", 0.0, 100.0, key='w_rent', on_change=update_weights, args=('w_rent',))
w_ism = st.sidebar.slider(f"ISM Prices (Services/Mfg) [{st.session_state['w_ism']:.1f}%]", 0.0, 100.0, key='w_ism', on_change=update_weights, args=('w_ism',))

st.sidebar.markdown(f"**Total Check:** {sum([w_cleveland, w_manheim, w_energy, w_rent, w_ism]):.1f}%")

# Pie Chart
st.sidebar.markdown("---")
st.sidebar.subheader("Source Composition")
active_weights = {k: v for k, v in {"Cleveland": w_cleveland, "Manheim": w_manheim, "Energy": w_energy, "Shelter": w_rent, "ISM": w_ism}.items() if v > 0}
if active_weights:
    fig_weights = go.Figure(data=[go.Pie(labels=list(active_weights.keys()), values=list(active_weights.values()), hole=.4)])
    fig_weights.update_layout(showlegend=False, margin=dict(t=0, b=0, l=0, r=0), height=200, paper_bgcolor='rgba(0,0,0,0)')
    st.sidebar.plotly_chart(fig_weights, use_container_width=True)


# Main Dashboard
st.title("🇺🇸 US CPI Prediction Simulation")
st.markdown(f"**Current Date:** {datetime.now().strftime('%Y-%m-%d')}")

# Fetch Historical Data
hist_df = scraper.fetch_historical_data(years=st.session_state.get('history_years', 2))

# Calculate Prediction
latest_actual_cpi = 326.03
if not hist_df.empty and "Actual CPI" in hist_df.columns:
    cpi_series = hist_df["Actual CPI"].dropna()
    if not cpi_series.empty:
        latest_actual_cpi = cpi_series.iloc[-1]

model = CPIModel(base_cpi=latest_actual_cpi)
weights_map = {
    'cleveland': st.session_state['w_cleveland'],
    'manheim': st.session_state['w_manheim'],
    'gas': st.session_state['w_energy'],
    'rent': st.session_state['w_rent'],
    'ism': st.session_state['w_ism']
}
predicted_cpi_value, predicted_mom = model.predict_cpi(data, weights_map)


# Tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs(["📊 Overview", "🏦 Cleveland", "🚗 Manheim", "⛽ Energy", "🏠 Shelter", "🏭 ISM"])

with tab1:
    col1, col2 = st.columns([1, 2])
    with col1:
        st.subheader("Predicted CPI (Next Month)")
        st.metric(label="Predicted CPI Index", value=f"{predicted_cpi_value:.2f}", delta=f"{predicted_mom*100:.2f}% MoM")
        st.info("💡 **Logic:** Weighted average of leading indicators.")
        
        st.subheader("Historical Data Table")
        if not hist_df.empty:
            st.dataframe(hist_df.tail(10), use_container_width=True)

    with col2:
        st.subheader("Integrated Trend Analysis")
        if not hist_df.empty:
            # Range buttons are always 1-10 years. We always fetch 10 years in the background.
            range_options = [f"{i} Year{'s' if i > 1 else ''}" for i in range(1, 11)]
            
            # Default to 2 Years (index 1) for the initial view
            time_range = st.radio("Display Range", range_options, index=1, horizontal=True)
            months = int(time_range.split()[0]) * 12
            
            # 1. Get data for selected time range
            plot_df = hist_df.tail(months).copy()
            
            # 2. Convert to Percent Change from Start (instead of normalization to 100)
            pct_change_df = plot_df.copy()
            for col in pct_change_df.columns:
                start_val = pct_change_df[col].iloc[0]
                if start_val != 0:
                    # Calculate percent change: ((current - start) / start) * 100
                    pct_change_df[col] = ((pct_change_df[col] - start_val) / start_val) * 100
                else:
                    pct_change_df[col] = 0
            
            # 3. Calculate forecast percent change
            if not plot_df.empty and "Actual CPI" in plot_df.columns:
                last_date = plot_df.index[-1]
                next_date = (last_date + pd.DateOffset(months=1))
                
                # Calculate percent change for forecast
                start_val = plot_df["Actual CPI"].iloc[0]
                if start_val != 0:
                    forecast_pct_change = ((predicted_cpi_value - start_val) / start_val) * 100
                else:
                    forecast_pct_change = 0
                
                # Plot
                fig = go.Figure()
                colors = {
                    'Actual CPI': 'black', 
                    'Energy (Gas)': '#00CC96', 
                    'Shelter (Rent)': '#AB63FA', 
                    'Used Cars': '#FFA15A',
                    'Cleveland (Median)': '#636EFA',
                    'ISM Manufacturing': '#EF553B',
                    'ISM Services': '#FFA500'
                }
                
                for col in pct_change_df.columns:
                    color = colors.get(col, None)
                    width = 4 if col == 'Actual CPI' else 2
                    dash = 'dashdot' if col == 'Cleveland (Median)' else 'solid'
                    if col == 'Actual CPI': dash = 'solid'
                    
                    fig.add_trace(go.Scatter(
                        x=pct_change_df.index, y=pct_change_df[col], 
                        name=col, 
                        line=dict(width=width, color=color, dash=dash)
                    ))
                
                # Add Projection Line for CPI
                proj_x = [pct_change_df.index[-1], next_date]
                proj_y = [pct_change_df["Actual CPI"].iloc[-1], forecast_pct_change]
                fig.add_trace(go.Scatter(
                    x=proj_x, y=proj_y,
                    name="CPI Forecast",
                    line=dict(width=4, color='red', dash='dot'),
                    mode='lines+markers'
                ))
            else:
                fig = go.Figure()

            fig.update_layout(
                hovermode="x unified",
                height=450,
                xaxis_title="Date",
                yaxis_title="% Change from Start",
                legend=dict(orientation="h", yanchor="top", y=-0.2, xanchor="center", x=0.5),
                margin=dict(l=0, r=0, t=20, b=0)
            )
            st.plotly_chart(fig, use_container_width=True)
            st.caption("ℹ️ Source: FRED. Shows percent change from the first data point in selected range.")

with tab2:
    st.header("Cleveland Fed Nowcast")
    d = data['cleveland']
    st.write(f"Status: {d.get('status', 'Active')}")
    col1, col2 = st.columns(2)
    col1.metric("CPI MoM Nowcast", f"{d['cpi_mom']}%")
    col2.metric("CPI YoY Nowcast", f"{d['cpi_yoy']}%")
    
    if not hist_df.empty and "Actual CPI" in hist_df.columns:
        st.subheader("Headline CPI Trend (Historical)")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist_df.index, y=hist_df["Actual CPI"], name="Actual CPI", line=dict(color='black', width=3)))
        fig.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

with tab3:
    st.header("Manheim Used Vehicle Index")
    d = data['manheim']
    st.metric("Index Value", f"{d['value']}", delta=f"{d.get('change_yoy', 0)}% YoY")
    
    if not hist_df.empty and "Used Cars" in hist_df.columns:
        st.subheader("Used Cars CPI Component Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist_df.index, y=hist_df["Used Cars"], name="Used Cars", line=dict(color='#FFA15A', width=3)))
        fig.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.header("Energy: EIA Gas Prices")
    d = data['gas']
    st.metric("National Regular Gas", f"${d['national_regular']}/gal")
    
    if not hist_df.empty and "Energy (Gas)" in hist_df.columns:
        st.subheader("National Gas Price Trend (EIA)")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist_df.index, y=hist_df["Energy (Gas)"], name="Gas Price", line=dict(color='#00CC96', width=3)))
        fig.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

with tab5:
    st.header("Shelter: Rent Index")
    d = data['rent']
    st.metric("ZORI Index", f"{d['zori_index']}")
    
    if not hist_df.empty and "Shelter (Rent)" in hist_df.columns:
        st.subheader("Shelter (Rent) Trend")
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=hist_df.index, y=hist_df["Shelter (Rent)"], name="Shelter", line=dict(color='#AB63FA', width=3)))
        fig.update_layout(height=350, margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)

with tab6:
    st.header("ISM Prices Paid Index")
    d = data['ism']
    col1, col2 = st.columns(2)
    col1.metric("Manufacturing Prices", d['manufacturing_prices'])
    col2.metric("Services Prices", d['services_prices'])
    
    if not hist_df.empty:
        col3, col4 = st.columns(2)
        with col3:
            if "ISM Manufacturing" in hist_df.columns:
                st.subheader("Manufacturing Prices Paid (FRED: NAPMPRI)")
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=hist_df.index, y=hist_df["ISM Manufacturing"], name="Mfg Prices", line=dict(color='#636EFA', width=3)))
                fig.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified")
                st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            if "ISM Services" in hist_df.columns:
                st.subheader("Services Prices Paid (FRED: NMUPRI)")
                fig = go.Figure()
                fig.add_trace(go.Scatter(x=hist_df.index, y=hist_df["ISM Services"], name="Svc Prices", line=dict(color='#EF553B', width=3)))
                fig.update_layout(height=300, margin=dict(l=0, r=0, t=20, b=0), hovermode="x unified")
                st.plotly_chart(fig, use_container_width=True)
    
    st.info("💡 **Interpretation:** Values above 50 indicate expansion (inflationary pressure), while values below 50 indicate contraction.")

if st.button("Refresh Data"):
    st.cache_data.clear()
    st.cache_resource.clear()
    st.rerun()
