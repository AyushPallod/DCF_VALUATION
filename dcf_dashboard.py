"""
INTERACTIVE DCF DASHBOARD
Streamlit app for real-time valuation analysis

Run with: streamlit run dcf_dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import yfinance as yf
from datetime import datetime
import plotly.graph_objects as go
import plotly.express as px

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="DCF Valuation Model - Microsoft",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
    <style>
    .main {
        padding-top: 0rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# SIDEBAR: USER INPUTS
# ============================================================================

with st.sidebar:
    st.title("⚙️ DCF Model Parameters")
    st.divider()
    
    # Company selection
    company = st.selectbox(
        "Select Company",
        ["MSFT (Microsoft)", "AAPL (Apple)", "GOOG (Google)"],
        index=0
    )
    ticker = company.split()[0]
    
    st.divider()
    st.subheader("Valuation Assumptions")
    
    col1, col2 = st.columns(2)
    with col1:
        wacc = st.slider(
            "WACC (%)",
            min_value=5.0,
            max_value=12.0,
            value=8.2,
            step=0.1,
            help="Weighted Average Cost of Capital"
        ) / 100
        
        forecast_years = st.slider(
            "Forecast Period (Years)",
            min_value=5,
            max_value=15,
            value=10,
            step=1
        )
    
    with col2:
        terminal_growth = st.slider(
            "Terminal Growth Rate (%)",
            min_value=1.0,
            max_value=4.0,
            value=2.5,
            step=0.1
        ) / 100
        
        tax_rate = st.slider(
            "Tax Rate (%)",
            min_value=10,
            max_value=30,
            value=15,
            step=1
        ) / 100
    
    st.divider()
    st.subheader("Revenue Growth Assumptions")
    
    scenario_choice = st.radio(
        "Select Scenario",
        ["Custom", "Base Case", "Bull Case", "Bear Case"],
        index=0
    )
    
    if scenario_choice == "Custom":
        col1, col2 = st.columns(2)
        with col1:
            revenue_growth = st.slider(
                "Revenue Growth (%)",
                min_value=1.0,
                max_value=15.0,
                value=8.0,
                step=0.5
            ) / 100
            
            ebitda_margin = st.slider(
                "EBITDA Margin (%)",
                min_value=20,
                max_value=50,
                value=42,
                step=1
            ) / 100
        
        with col2:
            capex_pct = st.slider(
                "CapEx (% of Revenue)",
                min_value=1.0,
                max_value=10.0,
                value=2.5,
                step=0.1
            ) / 100
            
            nwc_pct = st.slider(
                "NWC Change (% of Rev Growth)",
                min_value=0.0,
                max_value=5.0,
                value=2.0,
                step=0.1
            ) / 100
    
    else:
        scenarios_dict = {
            "Base Case": {'revenue_growth': 0.08, 'ebitda_margin': 0.42, 'capex_pct': 0.025, 'nwc_pct': 0.02},
            "Bull Case": {'revenue_growth': 0.11, 'ebitda_margin': 0.46, 'capex_pct': 0.022, 'nwc_pct': 0.015},
            "Bear Case": {'revenue_growth': 0.04, 'ebitda_margin': 0.38, 'capex_pct': 0.030, 'nwc_pct': 0.025},
        }
        scenario_params = scenarios_dict[scenario_choice]
        revenue_growth = scenario_params['revenue_growth']
        ebitda_margin = scenario_params['ebitda_margin']
        capex_pct = scenario_params['capex_pct']
        nwc_pct = scenario_params['nwc_pct']

# ============================================================================
# MAIN CONTENT
# ============================================================================

st.title(f"📊 DCF Valuation Model: {company}")
st.caption(f"Interactive Discounted Cash Flow Analysis | Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Fetch stock data
@st.cache_resource
def fetch_stock_data(ticker):
    stock = yf.Ticker(ticker)
    return stock

stock = fetch_stock_data(ticker)
current_price = stock.info.get('currentPrice', 0)

# ============================================================================
# DCF CALCULATION FUNCTION
# ============================================================================

def calculate_dcf(ticker, forecast_years, revenue_growth, ebitda_margin, capex_pct, nwc_pct, wacc, terminal_growth, tax_rate):
    """Calculate complete DCF valuation"""
    
    stock = fetch_stock_data(ticker)
    
    try:
        # Get historical data
        annual_financials = stock.income_stmt
        revenue_history = annual_financials.loc['Total Revenue'] / 1e9
        
        base_revenue = revenue_history.iloc[0]
        
        # Build forecast
        years = np.arange(1, forecast_years + 1)
        revenues = np.zeros(forecast_years)
        ebitda = np.zeros(forecast_years)
        nopat = np.zeros(forecast_years)
        fcf = np.zeros(forecast_years)
        
        for i in range(forecast_years):
            if i == 0:
                revenues[i] = base_revenue * (1 + revenue_growth)
            else:
                revenues[i] = revenues[i-1] * (1 + revenue_growth)
            
            ebitda[i] = revenues[i] * ebitda_margin
            da = revenues[i] * 0.03
            ebit = ebitda[i] - da
            nopat[i] = ebit * (1 - tax_rate)
            capex = revenues[i] * capex_pct
            nwc_change = revenues[i] * nwc_pct
            fcf[i] = nopat[i] + da - capex - nwc_change
        
        # Create forecast dataframe
        forecast_df = pd.DataFrame({
            'Year': years,
            'Revenue': revenues,
            'EBITDA': ebitda,
            'FCF': fcf
        })
        
        # Calculate PV of FCF
        discount_factors = np.array([(1 / (1 + wacc) ** i) for i in range(1, forecast_years + 1)])
        pv_fcf = (fcf * discount_factors).sum()
        
        # Terminal Value
        terminal_fcf = fcf[-1] * (1 + terminal_growth)
        terminal_value = terminal_fcf / (wacc - terminal_growth)
        pv_terminal = terminal_value * discount_factors[-1]
        
        # Enterprise Value
        ev = pv_fcf + pv_terminal
        
        # Get balance sheet items
        balance_sheet = stock.balance_sheet
        cash = balance_sheet.loc['Cash'].iloc[0] / 1e9 if 'Cash' in balance_sheet.index else 5
        debt = balance_sheet.loc['Total Debt'].iloc[0] / 1e9 if 'Total Debt' in balance_sheet.index else 10
        
        # Shares outstanding
        shares = stock.info.get('sharesOutstanding', 7.645e9) / 1e9
        
        # Equity value & per share
        equity_value = ev - debt + cash
        per_share = equity_value / shares
        
        return {
            'forecast_df': forecast_df,
            'ev': ev,
            'pv_fcf': pv_fcf,
            'pv_terminal': pv_terminal,
            'terminal_value': terminal_value,
            'equity_value': equity_value,
            'per_share': per_share,
            'shares': shares,
            'cash': cash,
            'debt': debt
        }
    
    except Exception as e:
        st.error(f"Error in DCF calculation: {e}")
        return None

# Calculate DCF
dcf_result = calculate_dcf(ticker, forecast_years, revenue_growth, ebitda_margin, capex_pct, nwc_pct, wacc, terminal_growth, tax_rate)

if dcf_result:
    # ============================================================================
    # KEY METRICS (TOP)
    # ============================================================================
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric(
            "Valuation (Per Share)",
            f"${dcf_result['per_share']:.2f}",
            delta=f"{((dcf_result['per_share'] / current_price - 1) * 100):+.1f}%",
            delta_color="normal" if dcf_result['per_share'] > current_price else "inverse"
        )
    
    with col2:
        st.metric(
            "Current Price",
            f"${current_price:.2f}"
        )
    
    with col3:
        upside = ((dcf_result['per_share'] / current_price - 1) * 100)
        st.metric(
            "Upside/Downside",
            f"{upside:+.1f}%",
            delta_color="normal" if upside > 0 else "inverse"
        )
    
    with col4:
        st.metric(
            "Enterprise Value",
            f"${dcf_result['ev']:.1f}B"
        )
    
    with col5:
        st.metric(
            "Equity Value",
            f"${dcf_result['equity_value']:.1f}B"
        )
    
    st.divider()
    
    # ============================================================================
    # CHARTS
    # ============================================================================
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Revenue & FCF Forecast")
        
        fig = go.Figure()
        
        fig.add_trace(go.Bar(
            x=dcf_result['forecast_df']['Year'],
            y=dcf_result['forecast_df']['Revenue'],
            name='Revenue',
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Scatter(
            x=dcf_result['forecast_df']['Year'],
            y=dcf_result['forecast_df']['FCF'],
            name='Free Cash Flow',
            mode='lines+markers',
            line=dict(color='darkblue', width=3),
            yaxis='y2'
        ))
        
        fig.update_layout(
            xaxis=dict(title='Year'),
            yaxis=dict(title='Revenue ($B)'),
            yaxis2=dict(title='FCF ($B)', overlaying='y', side='right'),
            hovermode='x unified',
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.subheader("Valuation Components")
        
        components = {
            'PV of FCF\n(Forecast)': dcf_result['pv_fcf'],
            'PV of Terminal\nValue': dcf_result['pv_terminal']
        }
        
        fig = go.Figure(data=[
            go.Pie(
                labels=list(components.keys()),
                values=list(components.values()),
                hole=0.3,
                textinfo='label+percent+value'
            )
        ])
        
        fig.update_traces(texttemplate='%{label}<br>$%{value:.0f}B<br>(%{percent})')
        fig.update_layout(height=400)
        
        st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # ============================================================================
    # SENSITIVITY ANALYSIS
    # ============================================================================
    
    st.subheader("Sensitivity Analysis: Value per Share (WACC vs Terminal Growth)")
    
    # Create sensitivity matrix
    wacc_range = np.arange(0.05, 0.13, 0.01)
    tgr_range = np.arange(0.01, 0.045, 0.005)
    sensitivity_matrix = np.zeros((len(wacc_range), len(tgr_range)))
    
    for i, w in enumerate(wacc_range):
        for j, t in enumerate(tgr_range):
            # Quick recalc
            if w > t:  # WACC must be > terminal growth
                discount_factors_sens = np.array([(1 / (1 + w) ** k) for k in range(1, forecast_years + 1)])
                pv_fcf_sens = (dcf_result['forecast_df']['FCF'].values * discount_factors_sens).sum()
                terminal_fcf_sens = dcf_result['forecast_df']['FCF'].iloc[-1] * (1 + t)
                terminal_value_sens = terminal_fcf_sens / (w - t)
                pv_terminal_sens = terminal_value_sens * discount_factors_sens[-1]
                ev_sens = pv_fcf_sens + pv_terminal_sens
                equity_value_sens = ev_sens - dcf_result['debt'] + dcf_result['cash']
                per_share_sens = equity_value_sens / dcf_result['shares']
                sensitivity_matrix[i, j] = per_share_sens
            else:
                sensitivity_matrix[i, j] = np.nan
    
    fig = go.Figure(data=go.Heatmap(
        z=sensitivity_matrix,
        x=[f"{t:.1%}" for t in tgr_range],
        y=[f"{w:.1%}" for w in wacc_range],
        colorscale='RdYlGn',
        text=np.round(sensitivity_matrix, 0),
        texttemplate='$%{text:.0f}',
        textfont={"size": 10},
        colorbar=dict(title="Value ($)")
    ))
    
    fig.update_layout(
        xaxis_title='Terminal Growth Rate',
        yaxis_title='WACC',
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    st.divider()
    
    # ============================================================================
    # DETAILED FORECAST TABLE
    # ============================================================================
    
    st.subheader("10-Year Forecast Details")
    
    display_df = dcf_result['forecast_df'].copy()
    display_df = display_df.round(2)
    
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            'Year': st.column_config.NumberColumn(format='%d'),
            'Revenue': st.column_config.NumberColumn(format='$%.2f B'),
            'EBITDA': st.column_config.NumberColumn(format='$%.2f B'),
            'FCF': st.column_config.NumberColumn(format='$%.2f B'),
        }
    )
    
    st.divider()
    
    # ============================================================================
    # ASSUMPTIONS SUMMARY
    # ============================================================================
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        **Key Assumptions**
        - WACC: **{wacc:.1%}**
        - Terminal Growth: **{terminal_growth:.1%}**
        - Tax Rate: **{tax_rate:.0%}**
        - Forecast: **{forecast_years} years**
        """)
    
    with col2:
        st.markdown(f"""
        **Revenue Assumptions**
        - Growth Rate: **{revenue_growth:.1%}**
        - EBITDA Margin: **{ebitda_margin:.0%}**
        - CapEx (% Rev): **{capex_pct:.1%}**
        - NWC (% Rev Δ): **{nwc_pct:.1%}**
        """)
    
    with col3:
        st.markdown(f"""
        **Valuation Bridge**
        - PV FCF: **${dcf_result['pv_fcf']:.1f}B**
        - PV Terminal: **${dcf_result['pv_terminal']:.1f}B**
        - Enterprise Value: **${dcf_result['ev']:.1f}B**
        """)
    
    with col4:
        st.markdown(f"""
        **Balance Sheet Items**
        - Cash: **${dcf_result['cash']:.1f}B**
        - Debt: **${dcf_result['debt']:.1f}B**
        - Shares Out: **{dcf_result['shares']:.2f}B**
        """)

else:
    st.error("Unable to fetch data. Please check the ticker symbol.")

# ============================================================================
# FOOTER
# ============================================================================

st.divider()
st.caption("📌 **Disclaimer**: This model is for educational purposes only. Not investment advice. Use at your own risk.")
st.caption("Built with Streamlit | Data from Yahoo Finance | DCF Valuation Framework")