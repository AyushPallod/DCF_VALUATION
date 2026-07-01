# """
# INTERACTIVE DCF DASHBOARD - UNIVERSAL VERSION
# Streamlit app for real-time DCF analysis of ANY company worldwide

# Run with: streamlit run dcf_dashboard.py
# """

# import streamlit as st
# import pandas as pd
# import numpy as np
# import matplotlib.pyplot as plt
# import seaborn as sns
# import yfinance as yf
# from datetime import datetime
# import plotly.graph_objects as go
# import plotly.express as px
# import warnings
# warnings.filterwarnings('ignore')

# # ============================================================================
# # PAGE CONFIG
# # ============================================================================

# st.set_page_config(
#     page_title="DCF Valuation Model",
#     page_icon="📊",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

# st.markdown("""
#     <style>
#     .main {
#         padding-top: 0rem;
#     }
#     .metric-card {
#         background-color: #f0f2f6;
#         padding: 20px;
#         border-radius: 10px;
#         margin: 10px 0;
#     }
#     </style>
#     """, unsafe_allow_html=True)

# # ============================================================================
# # SIDEBAR: USER INPUTS
# # ============================================================================

# with st.sidebar:
#     st.title("⚙️ DCF Model Parameters")
#     st.divider()
    
#     # Company selection - UNIVERSAL
#     st.subheader("📊 Select Company")
    
#     company_choice = st.radio(
#         "Choose how to select company:",
#         ["From List", "Enter Custom Ticker"],
#         horizontal=True
#     )
    
#     if company_choice == "From List":
#         company = st.selectbox(
#             "Select Company",
#             [
#                 "MSFT (Microsoft)",
#                 "AAPL (Apple)",
#                 "GOOG (Google)",
#                 "NVDA (NVIDIA)",
#                 "TSLA (Tesla)",
#                 "AMZN (Amazon)",
#                 "META (Meta)",
#                 "JPM (JPMorgan)",
#                 # Indian Companies
#                 "RELIANCE.NS (Reliance Industries)",
#                 "TCS.NS (Tata Consultancy Services)",
#                 "INFY.NS (Infosys)",
#                 "WIPRO.NS (Wipro)",
#                 "SBIN.NS (State Bank of India)",
#                 "HDFC.NS (HDFC Bank)",
#                 "ITC.NS (ITC Limited)",
#                 # Other regions
#                 "0700.HK (Tencent - Hong Kong)",
#                 "SAP (SAP - Germany)",
#                 "ASML.AS (ASML - Netherlands)",
#             ],
#             index=0
#         )
#         ticker = company.split()[0]
#     else:
#         col1, col2 = st.columns([3, 1])
#         with col1:
#             ticker = st.text_input(
#                 "Enter ticker symbol",
#                 value="MSFT",
#                 placeholder="e.g., AAPL, TCS.NS, 0700.HK, SAP",
#                 help="Format: TICKER or TICKER.EXCHANGE\n• US: AAPL, MSFT\n• India NSE: TCS.NS, RELIANCE.NS\n• India BSE: TCS.BO\n• Hong Kong: 0700.HK\n• Europe: SAP, ASML.AS"
#             ).strip().upper()
#         with col2:
#             if st.button("🔍 Search"):
#                 st.rerun()
    
#     st.caption(f"📈 Analyzing: **{ticker}**")
#     st.divider()
    
#     st.subheader("Valuation Assumptions")
    
#     col1, col2 = st.columns(2)
#     with col1:
#         wacc = st.slider(
#             "WACC (%)",
#             min_value=5.0,
#             max_value=15.0,
#             value=8.2,
#             step=0.1,
#             help="Weighted Average Cost of Capital"
#         ) / 100
        
#         forecast_years = st.slider(
#             "Forecast Period (Years)",
#             min_value=5,
#             max_value=15,
#             value=10,
#             step=1
#         )
    
#     with col2:
#         terminal_growth = st.slider(
#             "Terminal Growth Rate (%)",
#             min_value=1.0,
#             max_value=4.0,
#             value=2.5,
#             step=0.1
#         ) / 100
        
#         tax_rate = st.slider(
#             "Tax Rate (%)",
#             min_value=10,
#             max_value=40,
#             value=15,
#             step=1
#         ) / 100
    
#     st.divider()
#     st.subheader("Revenue Growth Assumptions")
    
#     scenario_choice = st.radio(
#         "Select Scenario",
#         ["Custom", "Base Case", "Bull Case", "Bear Case"],
#         index=0
#     )
    
#     if scenario_choice == "Custom":
#         col1, col2 = st.columns(2)
#         with col1:
#             revenue_growth = st.slider(
#                 "Revenue Growth (%)",
#                 min_value=1.0,
#                 max_value=20.0,
#                 value=8.0,
#                 step=0.5
#             ) / 100
            
#             ebitda_margin = st.slider(
#                 "EBITDA Margin (%)",
#                 min_value=5,
#                 max_value=60,
#                 value=42,
#                 step=1
#             ) / 100
        
#         with col2:
#             capex_pct = st.slider(
#                 "CapEx (% of Revenue)",
#                 min_value=0.5,
#                 max_value=15.0,
#                 value=2.5,
#                 step=0.1
#             ) / 100
            
#             nwc_pct = st.slider(
#                 "NWC Change (% of Rev Growth)",
#                 min_value=0.0,
#                 max_value=10.0,
#                 value=2.0,
#                 step=0.1
#             ) / 100
    
#     else:
#         scenarios_dict = {
#             "Base Case": {'revenue_growth': 0.08, 'ebitda_margin': 0.42, 'capex_pct': 0.025, 'nwc_pct': 0.02},
#             "Bull Case": {'revenue_growth': 0.12, 'ebitda_margin': 0.46, 'capex_pct': 0.022, 'nwc_pct': 0.015},
#             "Bear Case": {'revenue_growth': 0.04, 'ebitda_margin': 0.38, 'capex_pct': 0.030, 'nwc_pct': 0.025},
#         }
#         scenario_params = scenarios_dict[scenario_choice]
#         revenue_growth = scenario_params['revenue_growth']
#         ebitda_margin = scenario_params['ebitda_margin']
#         capex_pct = scenario_params['capex_pct']
#         nwc_pct = scenario_params['nwc_pct']

# # ============================================================================
# # MAIN CONTENT
# # ============================================================================

# st.title(f"📊 DCF Valuation Model")
# st.caption(f"Interactive Discounted Cash Flow Analysis | Stock: **{ticker}** | Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# # Fetch stock data
# @st.cache_resource
# def fetch_stock_data(ticker):
#     try:
#         stock = yf.Ticker(ticker)
#         return stock
#     except Exception as e:
#         st.error(f"Error fetching data for {ticker}: {e}")
#         return None

# stock = fetch_stock_data(ticker)

# if stock is None:
#     st.error(f"❌ Could not find ticker: **{ticker}**\n\nTips:\n• Check spelling\n• Use .NS for NSE (India)\n• Use .BO for BSE (India)\n• Use .HK for Hong Kong\n• Use full ticker for US stocks")
#     st.stop()

# try:
#     current_price = stock.info.get('currentPrice', None)
# except:
#     current_price = None

# # ============================================================================
# # DCF CALCULATION FUNCTION
# # ============================================================================

# def calculate_dcf(ticker, forecast_years, revenue_growth, ebitda_margin, capex_pct, nwc_pct, wacc, terminal_growth, tax_rate):
#     """Calculate complete DCF valuation"""
    
#     try:
#         stock = fetch_stock_data(ticker)
        
#         # Get historical data
#         annual_financials = stock.income_stmt
        
#         if annual_financials.empty:
#             return None
        
#         revenue_history = annual_financials.loc['Total Revenue'] / 1e9 if 'Total Revenue' in annual_financials.index else None
        
#         if revenue_history is None or len(revenue_history) == 0:
#             return None
        
#         # Remove NaN and sort
#         revenue_history = revenue_history.dropna().sort_index()
        
#         if len(revenue_history) < 2:
#             return None
        
#         base_revenue = revenue_history.iloc[0]
        
#         # Build forecast
#         years = np.arange(1, forecast_years + 1)
#         revenues = np.zeros(forecast_years)
#         ebitda = np.zeros(forecast_years)
#         nopat = np.zeros(forecast_years)
#         fcf = np.zeros(forecast_years)
        
#         for i in range(forecast_years):
#             if i == 0:
#                 revenues[i] = base_revenue * (1 + revenue_growth)
#             else:
#                 revenues[i] = revenues[i-1] * (1 + revenue_growth)
            
#             ebitda[i] = revenues[i] * ebitda_margin
#             da = revenues[i] * 0.03
#             ebit = ebitda[i] - da
#             nopat[i] = ebit * (1 - tax_rate)
#             capex = revenues[i] * capex_pct
#             nwc_change = revenues[i] * nwc_pct
#             fcf[i] = nopat[i] + da - capex - nwc_change
        
#         # Create forecast dataframe
#         forecast_df = pd.DataFrame({
#             'Year': years,
#             'Revenue': revenues,
#             'EBITDA': ebitda,
#             'FCF': fcf
#         })
        
#         # Calculate PV of FCF
#         discount_factors = np.array([(1 / (1 + wacc) ** i) for i in range(1, forecast_years + 1)])
#         pv_fcf = (fcf * discount_factors).sum()
        
#         # Terminal Value
#         if wacc > terminal_growth:
#             terminal_fcf = fcf[-1] * (1 + terminal_growth)
#             terminal_value = terminal_fcf / (wacc - terminal_growth)
#             pv_terminal = terminal_value * discount_factors[-1]
#         else:
#             terminal_value = 0
#             pv_terminal = 0
        
#         # Enterprise Value
#         ev = pv_fcf + pv_terminal
        
#         # Get balance sheet items
#         try:
#             balance_sheet = stock.balance_sheet
#             cash = balance_sheet.loc['Cash And Cash Equivalents'].iloc[0] / 1e9 if 'Cash And Cash Equivalents' in balance_sheet.index else 5
#         except:
#             cash = 5
        
#         try:
#             debt = balance_sheet.loc['Total Debt'].iloc[0] / 1e9 if 'Total Debt' in balance_sheet.index else 10
#         except:
#             debt = 10
        
#         # Shares outstanding
#         try:
#             shares = stock.info.get('sharesOutstanding', 1e9) / 1e9
#         except:
#             shares = 1
        
#         # Equity value & per share
#         equity_value = ev - debt + cash
#         per_share = equity_value / shares if shares > 0 else 0
        
#         return {
#             'forecast_df': forecast_df,
#             'ev': ev,
#             'pv_fcf': pv_fcf,
#             'pv_terminal': pv_terminal,
#             'terminal_value': terminal_value,
#             'equity_value': equity_value,
#             'per_share': per_share,
#             'shares': shares,
#             'cash': cash,
#             'debt': debt
#         }
    
#     except Exception as e:
#         st.error(f"Error in DCF calculation: {e}")
#         return None

# # Calculate DCF
# dcf_result = calculate_dcf(ticker, forecast_years, revenue_growth, ebitda_margin, capex_pct, nwc_pct, wacc, terminal_growth, tax_rate)

# if dcf_result is None:
#     st.warning(f"⚠️ Insufficient data for **{ticker}**\n\nPossible reasons:\n• Company may be too new\n• Limited financial history\n• Ticker may be incorrect\n• Data not available in Yahoo Finance\n\nTry another ticker!")
#     st.stop()

# # ============================================================================
# # KEY METRICS (TOP)
# # ============================================================================

# col1, col2, col3, col4, col5 = st.columns(5)

# with col1:
#     st.metric(
#         "Valuation (Per Share)",
#         f"${dcf_result['per_share']:.2f}" if dcf_result['per_share'] > 0 else "N/A",
#         delta=f"{((dcf_result['per_share'] / current_price - 1) * 100):+.1f}%" if current_price and current_price > 0 else None,
#         delta_color="normal" if (current_price and dcf_result['per_share'] > current_price) else "inverse"
#     )

# with col2:
#     st.metric(
#         "Current Price",
#         f"${current_price:.2f}" if current_price else "N/A"
#     )

# with col3:
#     if current_price and current_price > 0:
#         upside = ((dcf_result['per_share'] / current_price - 1) * 100)
#         st.metric(
#             "Upside/Downside",
#             f"{upside:+.1f}%",
#             delta_color="normal" if upside > 0 else "inverse"
#         )
#     else:
#         st.metric("Upside/Downside", "N/A")

# with col4:
#     st.metric(
#         "Enterprise Value",
#         f"${dcf_result['ev']:.1f}B" if dcf_result['ev'] > 0 else "N/A"
#     )

# with col5:
#     st.metric(
#         "Equity Value",
#         f"${dcf_result['equity_value']:.1f}B" if dcf_result['equity_value'] > 0 else "N/A"
#     )

# st.divider()

# # ============================================================================
# # CHARTS
# # ============================================================================

# col1, col2 = st.columns(2)

# with col1:
#     st.subheader("Revenue & FCF Forecast")
    
#     fig = go.Figure()
    
#     fig.add_trace(go.Bar(
#         x=dcf_result['forecast_df']['Year'],
#         y=dcf_result['forecast_df']['Revenue'],
#         name='Revenue',
#         marker_color='lightblue'
#     ))
    
#     fig.add_trace(go.Scatter(
#         x=dcf_result['forecast_df']['Year'],
#         y=dcf_result['forecast_df']['FCF'],
#         name='Free Cash Flow',
#         mode='lines+markers',
#         line=dict(color='darkblue', width=3),
#         yaxis='y2'
#     ))
    
#     fig.update_layout(
#         xaxis=dict(title='Year'),
#         yaxis=dict(title='Revenue ($B)'),
#         yaxis2=dict(title='FCF ($B)', overlaying='y', side='right'),
#         hovermode='x unified',
#         height=400
#     )
    
#     st.plotly_chart(fig, use_container_width=True)

# with col2:
#     st.subheader("Valuation Components")
    
#     components = {
#         'PV of FCF\n(Forecast)': dcf_result['pv_fcf'],
#         'PV of Terminal\nValue': dcf_result['pv_terminal']
#     }
    
#     fig = go.Figure(data=[
#         go.Pie(
#             labels=list(components.keys()),
#             values=list(components.values()),
#             hole=0.3,
#         )
#     ])
    
#     fig.update_traces(texttemplate='%{label}<br>$%{value:.0f}B<br>(%{percent})')
#     fig.update_layout(height=400)
    
#     st.plotly_chart(fig, use_container_width=True)

# st.divider()

# # ============================================================================
# # SENSITIVITY ANALYSIS
# # ============================================================================

# st.subheader("Sensitivity Analysis: Value per Share (WACC vs Terminal Growth)")

# # Create sensitivity matrix
# wacc_range = np.arange(0.05, 0.16, 0.01)
# tgr_range = np.arange(0.01, 0.05, 0.005)
# sensitivity_matrix = np.zeros((len(wacc_range), len(tgr_range)))

# for i, w in enumerate(wacc_range):
#     for j, t in enumerate(tgr_range):
#         # Quick recalc
#         if w > t:  # WACC must be > terminal growth
#             discount_factors_sens = np.array([(1 / (1 + w) ** k) for k in range(1, forecast_years + 1)])
#             pv_fcf_sens = (dcf_result['forecast_df']['FCF'].values * discount_factors_sens).sum()
#             terminal_fcf_sens = dcf_result['forecast_df']['FCF'].iloc[-1] * (1 + t)
#             terminal_value_sens = terminal_fcf_sens / (w - t)
#             pv_terminal_sens = terminal_value_sens * discount_factors_sens[-1]
#             ev_sens = pv_fcf_sens + pv_terminal_sens
#             equity_value_sens = ev_sens - dcf_result['debt'] + dcf_result['cash']
#             per_share_sens = equity_value_sens / dcf_result['shares'] if dcf_result['shares'] > 0 else 0
#             sensitivity_matrix[i, j] = per_share_sens
#         else:
#             sensitivity_matrix[i, j] = np.nan

# fig = go.Figure(data=go.Heatmap(
#     z=sensitivity_matrix,
#     x=[f"{t:.1%}" for t in tgr_range],
#     y=[f"{w:.1%}" for w in wacc_range],
#     colorscale='RdYlGn',
#     text=np.round(sensitivity_matrix, 2),
#     texttemplate='$%{text:.2f}',
#     textfont={"size": 9},
#     colorbar=dict(title="Value ($)")
# ))

# fig.update_layout(
#     xaxis_title='Terminal Growth Rate',
#     yaxis_title='WACC',
#     height=400
# )

# st.plotly_chart(fig, use_container_width=True)

# st.divider()

# # ============================================================================
# # DETAILED FORECAST TABLE
# # ============================================================================

# st.subheader(f"{forecast_years}-Year Forecast Details")

# display_df = dcf_result['forecast_df'].copy()
# display_df = display_df.round(2)

# st.dataframe(
#     display_df,
#     use_container_width=True,
#     hide_index=True,
#     column_config={
#         'Year': st.column_config.NumberColumn(format='%d'),
#         'Revenue': st.column_config.NumberColumn(format='$%.2f B'),
#         'EBITDA': st.column_config.NumberColumn(format='$%.2f B'),
#         'FCF': st.column_config.NumberColumn(format='$%.2f B'),
#     }
# )

# st.divider()

# # ============================================================================
# # ASSUMPTIONS SUMMARY
# # ============================================================================

# col1, col2, col3, col4 = st.columns(4)

# with col1:
#     st.markdown(f"""
#     **Key Assumptions**
#     - WACC: **{wacc:.1%}**
#     - Terminal Growth: **{terminal_growth:.1%}**
#     - Tax Rate: **{tax_rate:.0%}**
#     - Forecast: **{forecast_years} years**
#     """)

# with col2:
#     st.markdown(f"""
#     **Revenue Assumptions**
#     - Growth Rate: **{revenue_growth:.1%}**
#     - EBITDA Margin: **{ebitda_margin:.0%}**
#     - CapEx (% Rev): **{capex_pct:.1%}**
#     - NWC (% Rev Δ): **{nwc_pct:.1%}**
#     """)

# with col3:
#     st.markdown(f"""
#     **Valuation Bridge**
#     - PV FCF: **${dcf_result['pv_fcf']:.1f}B**
#     - PV Terminal: **${dcf_result['pv_terminal']:.1f}B**
#     - Enterprise Value: **${dcf_result['ev']:.1f}B**
#     """)

# with col4:
#     st.markdown(f"""
#     **Balance Sheet Items**
#     - Cash: **${dcf_result['cash']:.1f}B**
#     - Debt: **${dcf_result['debt']:.1f}B**
#     - Shares Out: **{dcf_result['shares']:.2f}B**
#     """)

# # ============================================================================
# # FOOTER
# # ============================================================================

# st.divider()
# st.caption("📌 **Disclaimer**: For educational purposes only. Not investment advice. Use at your own risk.")
# st.caption("Built with Streamlit | Data from Yahoo Finance | DCF Valuation Framework")

"""
INTERACTIVE DCF DASHBOARD - SMART CURRENCY & ACTUAL YEARS
Streamlit app for real-time DCF analysis with auto currency from ticker and actual forecast years

Run with: streamlit run dcf_dashboard.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import yfinance as yf
from datetime import datetime, timedelta
import plotly.graph_objects as go
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CURRENCY CONFIGURATION
# ============================================================================

# Currency conversion rates (1 USD = X units)
CURRENCY_RATES = {
    'INR': 83.5,
    'HKD': 7.8,
    'EUR': 0.92,
    'GBP': 0.79,
    'JPY': 149.5,
    'CNY': 7.24,
    'AUD': 1.52,
    'CAD': 1.36,
    'SGD': 1.34,
    'MXN': 17.2,
}

CURRENCY_SYMBOLS = {
    'INR': '₹',
    'HKD': 'HK$',
    'EUR': '€',
    'GBP': '£',
    'JPY': '¥',
    'CNY': 'CN¥',
    'AUD': 'A$',
    'CAD': 'C$',
    'SGD': 'S$',
    'MXN': '$',
    'USD': '$',
}

def get_currency_for_ticker(ticker):
    """Auto-detect currency from ticker suffix (no hardcoding!)"""
    ticker_upper = ticker.upper()
    
    # Smart suffix detection
    if '.NS' in ticker_upper or '.BO' in ticker_upper:
        return 'INR'
    elif '.HK' in ticker_upper:
        return 'HKD'
    elif '.PA' in ticker_upper or '.F' in ticker_upper or '.AS' in ticker_upper or '.DE' in ticker_upper or '.VI' in ticker_upper:
        return 'EUR'
    elif '.L' in ticker_upper:
        return 'GBP'
    elif '.AX' in ticker_upper:
        return 'AUD'
    elif '.TO' in ticker_upper:
        return 'CAD'
    elif '.SG' in ticker_upper:
        return 'SGD'
    elif '.MX' in ticker_upper:
        return 'MXN'
    else:
        # Default to USD for any other ticker
        return 'USD'

# ============================================================================
# PAGE CONFIG
# ============================================================================

st.set_page_config(
    page_title="DCF Valuation Model",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# SIDEBAR: USER INPUTS
# ============================================================================

with st.sidebar:
    st.title("⚙️ DCF Model Parameters")
    st.divider()
    
    # Company selection
    st.subheader("📊 Select Company")
    
    company_choice = st.radio(
        "Choose how to select company:",
        ["From List", "Enter Custom Ticker"],
        horizontal=True
    )
    
    if company_choice == "From List":
        company = st.selectbox(
            "Select Company",
            [
                # US
                "MSFT (Microsoft - USA)",
                "AAPL (Apple - USA)",
                "GOOG (Google - USA)",
                "NVDA (NVIDIA - USA)",
                "TSLA (Tesla - USA)",
                "AMZN (Amazon - USA)",
                # India NSE
                "RELIANCE.NS (Reliance - India)",
                "TCS.NS (TCS - India)",
                "INFY.NS (Infosys - India)",
                "WIPRO.NS (Wipro - India)",
                "SBIN.NS (State Bank - India)",
                "HDFC.NS (HDFC Bank - India)",
                "HCLTECH.NS (HCL Tech - India)",
                "LT.NS (L&T - India)",
                # Hong Kong
                "0700.HK (Tencent - Hong Kong)",
                "9988.HK (Alibaba - Hong Kong)",
                "1398.HK (ICBC - Hong Kong)",
                # Europe
                "SAP (SAP - Germany)",
                "ASML.AS (ASML - Netherlands)",
                "LMVH.PA (LVMH - France)",
                # UK
                "SHEL.L (Shell - UK)",
                "HSBA.L (HSBC - UK)",
            ],
            index=0
        )
        ticker = company.split()[0]
    else:
        ticker = st.text_input(
            "Enter ticker symbol",
            value="MSFT",
            placeholder="e.g., AAPL, TCS.NS, 0700.HK, SAP.DE",
            help="Auto-detects currency from suffix:\n.NS/.BO=INR, .HK=HKD, .PA/.F/.AS=EUR, .L=GBP"
        ).strip().upper()
    
    # Auto-detect currency from ticker suffix
    currency = get_currency_for_ticker(ticker)
    currency_symbol = CURRENCY_SYMBOLS.get(currency, '$')
    # conversion_rate = CURRENCY_RATES.get(currency, 1.0)
    
    st.caption(f"🌍 Currency: **{currency}** ({currency_symbol})")
    st.caption(f"📈 Analyzing: **{ticker}**")
    st.divider()
    
    st.subheader("Valuation Assumptions")
    
    col1, col2 = st.columns(2)
    with col1:
        wacc = st.slider(
            "WACC (%)",
            min_value=5.0,
            max_value=15.0,
            value=8.2,
            step=0.1,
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
            max_value=40,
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
                max_value=25.0,
                value=10.0,
                step=0.5
            ) / 100
            
            ebitda_margin = st.slider(
                "EBITDA Margin (%)",
                min_value=5,
                max_value=60,
                value=40,
                step=1
            ) / 100
        
        with col2:
            capex_pct = st.slider(
                "CapEx (% of Revenue)",
                min_value=0.5,
                max_value=15.0,
                value=3.0,
                step=0.1
            ) / 100
            
            nwc_pct = st.slider(
                "NWC Change (% of Rev Growth)",
                min_value=0.0,
                max_value=10.0,
                value=2.0,
                step=0.1
            ) / 100
    
    else:
        scenarios_dict = {
            "Base Case": {'revenue_growth': 0.10, 'ebitda_margin': 0.40, 'capex_pct': 0.03, 'nwc_pct': 0.02},
            "Bull Case": {'revenue_growth': 0.15, 'ebitda_margin': 0.45, 'capex_pct': 0.025, 'nwc_pct': 0.015},
            "Bear Case": {'revenue_growth': 0.05, 'ebitda_margin': 0.35, 'capex_pct': 0.035, 'nwc_pct': 0.025},
        }
        scenario_params = scenarios_dict[scenario_choice]
        revenue_growth = scenario_params['revenue_growth']
        ebitda_margin = scenario_params['ebitda_margin']
        capex_pct = scenario_params['capex_pct']
        nwc_pct = scenario_params['nwc_pct']

# ============================================================================
# MAIN CONTENT
# ============================================================================

st.title(f"📊 DCF Valuation Model")
st.caption(f"Stock: **{ticker}** | Currency: **{currency}** ({currency_symbol}) | Updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")

# Fetch stock data
@st.cache_resource
def fetch_stock_data(ticker):
    try:
        stock = yf.Ticker(ticker)
        return stock
    except Exception as e:
        return None

stock = fetch_stock_data(ticker)

if stock is None:
    st.error(f"❌ Could not find ticker: **{ticker}**")
    st.stop()

try:
    current_price = stock.info.get('currentPrice', None)
except:
    current_price = None

# ============================================================================
# DCF CALCULATION FUNCTION
# ============================================================================

def calculate_dcf(ticker, forecast_years, revenue_growth, ebitda_margin, capex_pct, nwc_pct, wacc, terminal_growth, tax_rate, currency):
    """Calculate complete DCF valuation"""
    
    try:
        stock = fetch_stock_data(ticker)
        annual_financials = stock.income_stmt
        
        if annual_financials.empty:
            return None
        
        revenue_history = annual_financials.loc['Total Revenue'] / 1e9 if 'Total Revenue' in annual_financials.index else None
        
        if revenue_history is None or len(revenue_history) == 0:
            return None
        
        revenue_history = revenue_history.dropna().sort_index()
        
        if len(revenue_history) < 2:
            return None
        
        base_revenue = revenue_history.iloc[0]
        
        # Generate actual calendar years (starting from next year)
        current_year = datetime.now().year
        forecast_years_actual = [current_year + i for i in range(1, forecast_years + 1)]
        
        # Build forecast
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
        
        # Create forecast dataframe with ACTUAL YEARS
        forecast_df = pd.DataFrame({
            'Year': forecast_years_actual,
            'Revenue': revenues,
            'EBITDA': ebitda,
            'FCF': fcf
        })
        
        # Calculate PV of FCF
        discount_factors = np.array([(1 / (1 + wacc) ** i) for i in range(1, forecast_years + 1)])
        pv_fcf = (fcf * discount_factors).sum()
        
        # Terminal Value
        if wacc > terminal_growth:
            terminal_fcf = fcf[-1] * (1 + terminal_growth)
            terminal_value = terminal_fcf / (wacc - terminal_growth)
            pv_terminal = terminal_value * discount_factors[-1]
        else:
            terminal_value = 0
            pv_terminal = 0
        
        # Enterprise Value
        ev = pv_fcf + pv_terminal
        
        # Get balance sheet items
        try:
            balance_sheet = stock.balance_sheet
            cash = balance_sheet.loc['Cash And Cash Equivalents'].iloc[0] / 1e9 if 'Cash And Cash Equivalents' in balance_sheet.index else 5
        except:
            cash = 5
        
        try:
            debt = balance_sheet.loc['Total Debt'].iloc[0] / 1e9 if 'Total Debt' in balance_sheet.index else 10
        except:
            debt = 10
        
        # Shares outstanding
        try:
            shares = stock.info.get('sharesOutstanding', 1e9) / 1e9
        except:
            shares = 1
        
        # Equity value & per share
        equity_value = ev - debt + cash
        per_share = equity_value / shares if shares > 0 else 0

        
        return {
            'forecast_df': forecast_df,
            'ev': ev,
            'pv_fcf': pv_fcf,
            'pv_terminal': pv_terminal,
            'terminal_value': terminal_value,
            'equity_value': equity_value,
            'per_share': per_share,
            'current_price': current_price,
            'shares': shares,
            'cash': cash,
            'debt': debt,
            'forecast_years_actual': forecast_years_actual,
        }
    
    except Exception as e:
        st.error(f"Error in DCF calculation: {e}")
        return None

# Calculate DCF
dcf_result = calculate_dcf(ticker, forecast_years, revenue_growth, ebitda_margin, capex_pct, nwc_pct, wacc, terminal_growth, tax_rate, currency)

if dcf_result is None:
    st.warning(f"⚠️ Insufficient data for **{ticker}**. Try another ticker!")
    st.stop()

# ============================================================================
# KEY METRICS (TOP)
# ============================================================================

col1, col2, col3, col4, col5 = st.columns(5)

with col1:
    st.metric(
        "Valuation (Local)",
        f"{currency_symbol}{dcf_result['per_share']:.2f}" if dcf_result['per_share'] > 0 else "N/A",
        delta=f"{((dcf_result['per_share'] / dcf_result['current_price'] - 1) * 100):+.1f}%" if dcf_result['current_price'] and dcf_result['current_price'] > 0 else None,
    )

with col2:
    st.metric(
        "Current Price (Local)",
        f"{currency_symbol}{dcf_result['current_price']:.2f}" if dcf_result['current_price'] else "N/A"
    )

with col3:
    if dcf_result['current_price'] and dcf_result['current_price'] > 0:
        upside = ((dcf_result['per_share'] / dcf_result['current_price'] - 1) * 100)
        st.metric(
            "Upside/Downside",
            f"{upside:+.1f}%"
        )
    else:
        st.metric("Upside/Downside", "N/A")

with col4:
    st.metric(
        "Enterprise Value",
        f"${dcf_result['ev']:.1f}B" if dcf_result['ev'] > 0 else "N/A"
    )

with col5:
    st.metric(
        "Equity Value",
        f"${dcf_result['equity_value']:.1f}B" if dcf_result['equity_value'] > 0 else "N/A"
    )

st.divider()

# ============================================================================
# CHARTS (NOW WITH ACTUAL YEARS)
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
        'PV of FCF': dcf_result['pv_fcf'],
        'PV of Terminal': dcf_result['pv_terminal']
    }
    
    fig = go.Figure(data=[
        go.Pie(
            labels=list(components.keys()),
            values=list(components.values()),
            hole=0.3,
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

wacc_range = np.arange(0.05, 0.16, 0.01)
tgr_range = np.arange(0.01, 0.05, 0.005)
sensitivity_matrix = np.zeros((len(wacc_range), len(tgr_range)))

for i, w in enumerate(wacc_range):
    for j, t in enumerate(tgr_range):
        if w > t:
            discount_factors_sens = np.array([(1 / (1 + w) ** k) for k in range(1, forecast_years + 1)])
            pv_fcf_sens = (dcf_result['forecast_df']['FCF'].values * discount_factors_sens).sum()
            terminal_fcf_sens = dcf_result['forecast_df']['FCF'].iloc[-1] * (1 + t)
            terminal_value_sens = terminal_fcf_sens / (w - t)
            pv_terminal_sens = terminal_value_sens * discount_factors_sens[-1]
            ev_sens = pv_fcf_sens + pv_terminal_sens
            equity_value_sens = ev_sens - dcf_result['debt'] + dcf_result['cash']
            per_share_sens = equity_value_sens / dcf_result['shares'] if dcf_result['shares'] > 0 else 0
            sensitivity_matrix[i, j] = per_share_sens 
        else:
            sensitivity_matrix[i, j] = np.nan

fig = go.Figure(data=go.Heatmap(
    z=sensitivity_matrix,
    x=[f"{t:.1%}" for t in tgr_range],
    y=[f"{w:.1%}" for w in wacc_range],
    colorscale='RdYlGn',
    text=np.round(sensitivity_matrix, 2),
    texttemplate=f'{currency_symbol}%{{text:.0f}}',
    textfont={"size": 9},
    colorbar=dict(title=f"Value ({currency_symbol})")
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

st.subheader(f"{forecast_years}-Year Forecast Details (Actual Calendar Years)")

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

st.divider()
st.caption(f"📌 All prices shown in {currency} ({currency_symbol}). Financial values in USD.")
st.caption("📌 For educational purposes only. Not investment advice.")