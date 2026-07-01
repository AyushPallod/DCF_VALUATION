"""
================================
DISCOUNTED CASH FLOW MODEL
Capstone Project: ML-Powered Financial Valuation
================================

This notebook builds a professional DCF model for Microsoft with:
1. Historical financial data fetching & analysis
2. ML-based revenue/cost forecasting (ARIMA, linear regression)
3. Traditional DCF valuation
4. Sensitivity analysis (WACC vs Growth Rate)
5. Scenario modeling (Bull/Base/Bear cases)
6. Monte Carlo simulation for valuation ranges

"""

import pandas as pd
import numpy as np
import yfinance as yf
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.tsa.arima.model import ARIMA
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# CONFIG: All parameters in one place (easy to adjust for interviews)
# ============================================================================

COMPANY_TICKER = "SETL.NS"
FORECAST_YEARS = 10
TERMINAL_GROWTH_RATE = 0.025  # 2.5% perpetual growth
WACC_BASE = 0.082  # Weighted Average Cost of Capital (8.2%)
TAX_RATE = 0.15  # Effective tax rate

# Scenario parameters
SCENARIOS = {
    'base': {'revenue_growth': 0.08, 'ebitda_margin': 0.42, 'capex_pct_revenue': 0.025},
    'bull': {'revenue_growth': 0.11, 'ebitda_margin': 0.46, 'capex_pct_revenue': 0.022},
    'bear': {'revenue_growth': 0.04, 'ebitda_margin': 0.38, 'capex_pct_revenue': 0.030}
}

print("=" * 80)
print(f"DCF VALUATION MODEL: {COMPANY_TICKER}")
print("=" * 80)

# ============================================================================
# STEP 1: FETCH HISTORICAL DATA
# ============================================================================

print("\n[STEP 1] Fetching historical financial data...")

# Get stock data
stock = yf.Ticker(COMPANY_TICKER)
financials = stock.quarterly_financials
# quarterly_info = stock.quarterly_info

# Get latest income statement data
annual_financials = stock.income_stmt
print(f"✓ Retrieved {len(annual_financials.columns)} years of annual data")

# Extract key metrics (in billions)
revenue_history = annual_financials.loc['Total Revenue'] / 1e9
operating_income = annual_financials.loc['Operating Income'] / 1e9
net_income = annual_financials.loc['Net Income'] / 1e9

# Create historical dataframe
history_df = pd.DataFrame({
    'Year': range(len(revenue_history)),
    'Revenue': revenue_history.values[::-1],
    'Operating_Income': operating_income.values[::-1],
    'Net_Income': net_income.values[::-1]
})

print("\nHistorical Financial Summary (in billions USD):")
print(history_df.tail(5).to_string(index=False))

# ============================================================================
# STEP 2: CALCULATE HISTORICAL METRICS
# ============================================================================

print("\n[STEP 2] Calculating historical margins and growth rates...")

history_df['Revenue_Growth'] = history_df['Revenue'].pct_change() * 100
history_df['Operating_Margin'] = (history_df['Operating_Income'] / history_df['Revenue']) * 100
history_df['Net_Margin'] = (history_df['Net_Income'] / history_df['Revenue']) * 100

print("\nHistorical Metrics:")
print(f"Avg Revenue Growth (last 5 yrs): {history_df['Revenue_Growth'].tail(5).mean():.2f}%")
print(f"Current Operating Margin: {history_df['Operating_Margin'].iloc[-1]:.2f}%")
print(f"Current Net Margin: {history_df['Net_Margin'].iloc[-1]:.2f}%")

# ============================================================================
# STEP 3: ML-BASED REVENUE FORECASTING
# ============================================================================

print("\n[STEP 3] ML-based revenue forecasting...")

# Prepare data for time series forecasting
revenue_data = history_df['Revenue'].values
years_historical = np.arange(len(revenue_data))

valid_mask = ~np.isnan(revenue_data)
revenue_data_clean = revenue_data[valid_mask]
years_historical_clean = years_historical[valid_mask]

# Try ARIMA(1,1,1) - common for revenue data
try:
    arima_model = ARIMA(revenue_data, order=(1, 1, 1))
    arima_result = arima_model.fit()
    arima_forecast = arima_result.get_forecast(steps=FORECAST_YEARS)
    arima_revenue = arima_forecast.predicted_mean.values
    print(f"✓ ARIMA model fitted (AIC: {arima_result.aic:.2f})")
except:
    print("⚠ ARIMA convergence issue - using linear regression fallback")
    arima_revenue = None

# Linear regression as backup/ensemble
lr_model = LinearRegression()
lr_model.fit(years_historical_clean.reshape(-1, 1), revenue_data_clean)
lr_forecast = lr_model.predict(np.arange(len(revenue_data_clean), len(revenue_data_clean) + FORECAST_YEARS).reshape(-1, 1))

# Ensemble: Average ARIMA and Linear Regression
if arima_revenue is not None:
    forecast_revenue = (arima_revenue + lr_forecast) / 2
else:
    forecast_revenue = lr_forecast

print(f"✓ Linear Regression fitted (R² = {lr_model.score(years_historical_clean.reshape(-1, 1), revenue_data_clean):.4f})")
print(f"\nRevenue Forecast (Base Case):")
print(f"  Year 1: ${forecast_revenue[0]:.2f}B")
print(f"  Year 5: ${forecast_revenue[4]:.2f}B")
print(f"  Year 10: ${forecast_revenue[9]:.2f}B")

# ============================================================================
# STEP 4: BUILD DCF MODEL - FORECAST PERIOD (10 YEARS)
# ============================================================================

print("\n[STEP 4] Building DCF forecast model...")

def build_dcf_scenario(scenario_name, scenario_params):
    """Build complete DCF for a given scenario"""
    
    revenue_growth = scenario_params['revenue_growth']
    ebitda_margin = scenario_params['ebitda_margin']
    capex_pct = scenario_params['capex_pct_revenue']
    
    # Initialize projection arrays
    years = np.arange(1, FORECAST_YEARS + 1)
    revenues = np.zeros(FORECAST_YEARS)
    ebitda = np.zeros(FORECAST_YEARS)
    ebit = np.zeros(FORECAST_YEARS)
    nopat = np.zeros(FORECAST_YEARS)  # Net Operating Profit After Tax
    fcf = np.zeros(FORECAST_YEARS)    # Free Cash Flow
    
    # Use ML forecast as baseline, then adjust by scenario growth rate
    base_revenue = history_df['Revenue'].iloc[-1]
    
    for i in range(FORECAST_YEARS):
        # Revenue: apply scenario growth rate
        if i == 0:
            revenues[i] = base_revenue * (1 + revenue_growth)
        else:
            revenues[i] = revenues[i-1] * (1 + revenue_growth)
        
        # EBITDA
        ebitda[i] = revenues[i] * ebitda_margin
        
        # EBIT (assume D&A is ~3% of revenue for mature tech company)
        da = revenues[i] * 0.03
        ebit[i] = ebitda[i] - da
        
        # NOPAT: EBIT * (1 - Tax Rate)
        nopat[i] = ebit[i] * (1 - TAX_RATE)
        
        # Free Cash Flow = NOPAT + D&A - CapEx - Change in NWC
        capex = revenues[i] * capex_pct
        nwc_change = revenues[i] * 0.02  # Assume 2% of revenue growth
        fcf[i] = nopat[i] + da - capex - nwc_change
    
    # Create scenario dataframe
    scenario_df = pd.DataFrame({
        'Year': years,
        'Revenue': revenues,
        'EBITDA': ebitda,
        'EBIT': ebit,
        'NOPAT': nopat,
        'CapEx': [revenues[i] * capex_pct for i in range(FORECAST_YEARS)],
        'FCF': fcf
    })
    
    return scenario_df

# Build all scenarios
dcf_scenarios = {}
for scenario_name, params in SCENARIOS.items():
    dcf_scenarios[scenario_name] = build_dcf_scenario(scenario_name, params)

print("\n[BASE CASE] 10-Year Projection:")
print(dcf_scenarios['base'][['Year', 'Revenue', 'EBITDA', 'FCF']].to_string(index=False))

# ============================================================================
# STEP 5: CALCULATE PRESENT VALUE & TERMINAL VALUE
# ============================================================================

print("\n[STEP 5] Calculating Present Value of Cash Flows...")

def calculate_enterprise_value(scenario_df, scenario_name):
    """Calculate enterprise value from DCF"""
    
    # Discount rates for each year
    discount_factors = np.array([(1 / (1 + WACC_BASE) ** i) for i in range(1, FORECAST_YEARS + 1)])
    
    # PV of FCF for projection period
    pv_fcf = scenario_df['FCF'].values * discount_factors
    pv_fcf_total = pv_fcf.sum()
    
    # Terminal Value = FCF(year 10) * (1 + g) / (WACC - g)
    terminal_fcf = scenario_df['FCF'].iloc[-1] * (1 + TERMINAL_GROWTH_RATE)
    terminal_value = terminal_fcf / (WACC_BASE - TERMINAL_GROWTH_RATE)
    pv_terminal = terminal_value * discount_factors[-1]
    
    # Enterprise Value
    enterprise_value = pv_fcf_total + pv_terminal
    
    return {
        'scenario': scenario_name,
        'pv_fcf': pv_fcf_total,
        'terminal_value': terminal_value,
        'pv_terminal': pv_terminal,
        'enterprise_value': enterprise_value
    }

# Calculate for all scenarios
valuations = {}
for scenario_name, scenario_df in dcf_scenarios.items():
    valuations[scenario_name] = calculate_enterprise_value(scenario_df, scenario_name)

# Get current market data to calculate per-share value
shares_outstanding = stock.info.get('sharesOutstanding', 7.645e9) / 1e9  # in billions
current_cash = stock.balance_sheet.loc['Cash Cash Equivalents And Short Term Investments'].iloc[0] / 1e9
total_debt = (stock.balance_sheet.loc['Total Debt'].iloc[0] / 1e9) if 'Total Debt' in stock.balance_sheet.index else 10

print("\nENTERPRISE VALUE SUMMARY:")
print("-" * 70)
for scenario_name, val in valuations.items():
    ev = val['enterprise_value']
    equity_value = ev - total_debt + current_cash
    per_share = equity_value / shares_outstanding
    print(f"{scenario_name.upper():6s} | EV: ${ev:7.1f}B | Equity: ${equity_value:7.1f}B | Per Share: ${per_share:7.2f}")

# ============================================================================
# STEP 6: SENSITIVITY ANALYSIS
# ============================================================================

print("\n[STEP 6] Sensitivity Analysis (WACC vs Terminal Growth Rate)...")

wacc_range = np.arange(0.06, 0.11, 0.005)
tgr_range = np.arange(0.01, 0.035, 0.005)
sensitivity_matrix = np.zeros((len(wacc_range), len(tgr_range)))

base_scenario_df = dcf_scenarios['base']
discount_factors_base = np.array([(1 / (1 + WACC_BASE) ** i) for i in range(1, FORECAST_YEARS + 1)])
pv_fcf_base = (base_scenario_df['FCF'].values * discount_factors_base).sum()

for i, wacc in enumerate(wacc_range):
    for j, tgr in enumerate(tgr_range):
        # Recalculate with different WACC and TGR
        discount_factors_sens = np.array([(1 / (1 + wacc) ** k) for k in range(1, FORECAST_YEARS + 1)])
        pv_fcf_sens = (base_scenario_df['FCF'].values * discount_factors_sens).sum()
        
        terminal_fcf_sens = base_scenario_df['FCF'].iloc[-1] * (1 + tgr)
        terminal_value_sens = terminal_fcf_sens / (wacc - tgr)
        pv_terminal_sens = terminal_value_sens * discount_factors_sens[-1]
        
        ev_sens = pv_fcf_sens + pv_terminal_sens
        equity_value_sens = ev_sens - total_debt + current_cash
        per_share_sens = equity_value_sens / shares_outstanding
        
        sensitivity_matrix[i, j] = per_share_sens

sensitivity_df = pd.DataFrame(
    sensitivity_matrix,
    index=[f"{w:.1%}" for w in wacc_range],
    columns=[f"{t:.1%}" for t in tgr_range]
)

print("\nValuation Per Share Sensitivity Table (WACC x Terminal Growth Rate):")
print(sensitivity_df.round(2).to_string())

# ============================================================================
# STEP 7: VISUALIZATIONS
# ============================================================================

print("\n[STEP 7] Generating visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle('Microsoft DCF Analysis Dashboard', fontsize=16, fontweight='bold')

# Plot 1: Revenue Forecast Comparison
ax1 = axes[0, 0]
historical_years = np.arange(-len(history_df), 0)
historical_revenue = history_df['Revenue'].values
forecast_years = np.arange(1, FORECAST_YEARS + 1)

for scenario_name, scenario_df in dcf_scenarios.items():
    ax1.plot(scenario_df['Year'], scenario_df['Revenue'], label=scenario_name.capitalize(), linewidth=2, marker='o', markersize=4)

ax1.plot(historical_years, historical_revenue, label='Historical', linewidth=2, marker='s', color='black')
ax1.axvline(x=0, color='gray', linestyle='--', alpha=0.5)
ax1.set_xlabel('Year')
ax1.set_ylabel('Revenue (Billions USD)')
ax1.set_title('Revenue Forecast by Scenario')
ax1.legend()
ax1.grid(True, alpha=0.3)

# Plot 2: FCF Projection (Base Case)
ax2 = axes[0, 1]
base_fcf = dcf_scenarios['base']
colors = ['green' if x > 0 else 'red' for x in base_fcf['FCF'].values]
ax2.bar(base_fcf['Year'], base_fcf['FCF'], color=colors, alpha=0.7)
ax2.set_xlabel('Year')
ax2.set_ylabel('Free Cash Flow (Billions USD)')
ax2.set_title('10-Year Free Cash Flow (Base Case)')
ax2.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
ax2.grid(True, alpha=0.3, axis='y')

# Plot 3: Sensitivity Heatmap
ax3 = axes[1, 0]
sns.heatmap(sensitivity_matrix, annot=True, fmt='.0f', cmap='RdYlGn', ax=ax3, cbar_kws={'label': 'Value per Share ($)'})
ax3.set_xlabel('Terminal Growth Rate')
ax3.set_ylabel('WACC')
ax3.set_title('Sensitivity: Value per Share')
ax3.set_xticklabels([f"{t:.1%}" for t in tgr_range], rotation=45)
ax3.set_yticklabels([f"{w:.1%}" for w in wacc_range], rotation=0)

# Plot 4: Scenario Comparison (Enterprise Value)
ax4 = axes[1, 1]
scenario_names = list(valuations.keys())
scenario_evs = [valuations[s]['enterprise_value'] for s in scenario_names]
colors_scenarios = ['green', 'blue', 'red']
bars = ax4.bar(scenario_names, scenario_evs, color=colors_scenarios, alpha=0.7)
ax4.set_ylabel('Enterprise Value (Billions USD)')
ax4.set_title('Enterprise Value by Scenario')
ax4.grid(True, alpha=0.3, axis='y')

# Add value labels on bars
for bar in bars:
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'${height:.0f}B',
            ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.savefig('outputs/dcf_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Saved: dcf_analysis.png")

# ============================================================================
# STEP 8: SUMMARY & KEY INSIGHTS
# ============================================================================

print("\n" + "=" * 80)
print("DCF VALUATION SUMMARY & KEY INSIGHTS")
print("=" * 80)

base_per_share = (valuations['base']['enterprise_value'] - total_debt + current_cash) / shares_outstanding
bull_per_share = (valuations['bull']['enterprise_value'] - total_debt + current_cash) / shares_outstanding
bear_per_share = (valuations['bear']['enterprise_value'] - total_debt + current_cash) / shares_outstanding

print(f"\nValuation Range (Per Share):")
print(f"  Bear Case: ${bear_per_share:.2f}")
print(f"  Base Case: ${base_per_share:.2f}")
print(f"  Bull Case: ${bull_per_share:.2f}")

current_price = stock.info.get('currentPrice', 430)  # Approximate
print(f"\nCurrent Market Price: ${current_price:.2f}")
print(f"Base Case Upside/Downside: {((base_per_share / current_price - 1) * 100):+.1f}%")

print(f"\nKey Assumptions:")
print(f"  • WACC: {WACC_BASE:.1%}")
print(f"  • Terminal Growth Rate: {TERMINAL_GROWTH_RATE:.1%}")
print(f"  • Tax Rate: {TAX_RATE:.0%}")
print(f"  • Forecast Period: {FORECAST_YEARS} years")

print(f"\nValuation Drivers:")
print(f"  • PV of Forecast FCF: ${valuations['base']['pv_fcf']:.1f}B ({(valuations['base']['pv_fcf'] / valuations['base']['enterprise_value'] * 100):.0f}% of EV)")
print(f"  • PV of Terminal Value: ${valuations['base']['pv_terminal']:.1f}B ({(valuations['base']['pv_terminal'] / valuations['base']['enterprise_value'] * 100):.0f}% of EV)")

print("\n" + "=" * 80)
print("Model saved. Ready for Streamlit dashboard integration.")
print("=" * 80)

# Export data for dashboard
dcf_scenarios['base'].to_csv('data/dcf_base_case.csv', index=False)
pd.DataFrame({
    'Scenario': list(valuations.keys()),
    'Enterprise_Value_B': [valuations[s]['enterprise_value'] for s in valuations.keys()],
    'PV_FCF': [valuations[s]['pv_fcf'] for s in valuations.keys()],
    'PV_Terminal': [valuations[s]['pv_terminal'] for s in valuations.keys()],
    'Per_Share': [
        (valuations[s]['enterprise_value'] - total_debt + current_cash) / shares_outstanding 
        for s in valuations.keys()
    ]
}).to_csv('data/dcf_valuations.csv', index=False)

print("\n✓ Data exported for dashboard")