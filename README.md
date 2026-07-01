# 📊 DCF Valuation Model

An interactive **Discounted Cash Flow (DCF)** analysis tool for stock valuation, built with Python and Streamlit. Combines rigorous financial modeling with ML-based revenue forecasting.

**🔗 [Live Dashboard](https://dcfvaluation-ayush1.streamlit.app/)** 

---

## 🎯 Overview

This project demonstrates **end-to-end financial analysis and software engineering**, bridging Machine Learning expertise with quantitative finance. The dashboard lets you adjust valuation assumptions in real-time and see how enterprise value, equity value, and per-share valuation change instantly.

### Key Capabilities

- **📈 10-Year Revenue Forecasting** using ARIMA time-series + linear regression ensemble
- **💰 Enterprise Valuation** with DCF framework (NOPAT, terminal value, WACC)
- **🎯 Scenario Analysis** (Bull/Base/Bear cases with custom assumptions)
- **📊 Sensitivity Heatmaps** showing valuation sensitivity to WACC and terminal growth rate
- **⚙️ Real-Time Interactivity** with parameter sliders for instant what-if analysis
- **🌍 Multi-Company Support** (Microsoft, Apple, Google, NVIDIA, Tesla, Amazon, or any ticker)

---

## 🚀 Live Demo

**[Open Dashboard](https://dcfvaluation-ayush1.streamlit.app/)**

### How to Use

1. **Select a company** from the dropdown in the sidebar
2. **Adjust assumptions**:
   - WACC (Weighted Average Cost of Capital)
   - Revenue growth rate
   - EBITDA margin
   - CapEx as % of revenue
   - Terminal growth rate
   - Tax rate
3. **View outputs**:
   - Valuation per share (compare to current market price)
   - 10-year cash flow forecast
   - Enterprise value breakdown
   - Sensitivity heatmap

---

## 📋 Methodology

### DCF Framework

**Free Cash Flow Calculation:**
```
FCF = NOPAT + D&A - CapEx - Δ NWC

Where:
  NOPAT = EBIT × (1 - Tax Rate)
  D&A = Depreciation & Amortization (~3% of revenue)
  CapEx = Capital expenditure (adjustable, ~2-3% of revenue)
  Δ NWC = Change in net working capital (~2% of revenue growth)
```

**Enterprise Value:**
```
EV = PV(FCF Year 1-10) + PV(Terminal Value)

Terminal Value = FCF(Year 10) × (1 + g) / (WACC - g)
Where g = terminal growth rate (default 2.5%)
```

**Per-Share Valuation:**
```
Equity Value = EV - Total Debt + Cash & Equivalents
Value per Share = Equity Value / Shares Outstanding
```

### Revenue Forecasting

Instead of simple linear growth, we use **ML ensemble approach**:

1. **ARIMA(1,1,1)**: Captures auto-correlated revenue trends
2. **Linear Regression**: Validates long-term growth pattern
3. **Ensemble**: Average both to reduce overfitting

This approach is more robust than historical averages alone and captures momentum/mean reversion dynamics.

### WACC Calculation

```
WACC = (E/V × Re) + (D/V × Rd × (1 - Tc))

Where:
  E/V = % of equity in capital structure
  Re = Cost of equity (CAPM: Rf + β × Rm)
  D/V = % of debt in capital structure
  Rd = Cost of debt
  Tc = Corporate tax rate
```

### Key Assumptions (Base Case - Microsoft)

| Assumption | Value | Rationale |
|-----------|-------|-----------|
| Revenue Growth | 8.0% | Historical 5-yr avg, conservative for tech leader |
| EBITDA Margin | 42% | Current operating efficiency |
| CapEx (% Revenue) | 2.5% | Asset-light tech business |
| WACC | 8.2% | Risk-adjusted cost of capital |
| Terminal Growth | 2.5% | Slightly above GDP growth |
| Tax Rate | 15% | Effective tax rate |


### Discounted Cash Flow (DCF) Valuation Pipeline

```mermaid
flowchart TD

A["**Step 1: Collect Historical Data (Past 5 Years)**<br/>Revenue, Operating Income, Net Income<br/>Source: Yahoo Finance"] -->

B["**Step 2: Project Financials (Next 10 Years)**<br/>Forecast Revenue using user-defined growth rate<br/>Estimate EBITDA → NOPAT → Free Cash Flow (FCF)"] -->

C["**Step 3: Discount Future Cash Flows**<br/>PV = FCF / (1 + WACC)^t<br/>Calculate Present Value of each projected FCF"] -->

D["**Step 4: Estimate Terminal Value**<br/>TV = FCF₁₀ × (1 + TGR) / (WACC − TGR)<br/>Discount Terminal Value to Present"] -->

E["**Step 5: Enterprise Value (EV)**<br/>EV = Σ PV(FCFs) + PV(Terminal Value)"] -->

F["**Step 6: Equity Value**<br/>Equity Value = Enterprise Value − Total Debt + Cash"] -->

G["**Step 7: Intrinsic Value Per Share**<br/>Intrinsic Price = Equity Value / Shares Outstanding"]
```
---

## 📊 Base Case Valuation (Microsoft)

| Metric | Value |
|--------|-------|
| **Enterprise Value** | ~$3,125B |
| **Less: Net Debt** | ~$110B |
| **Equity Value** | ~$3,015B |
| **Shares Outstanding** | 7.64B |
| **Value per Share** | **~$395** |
| **Current Market Price** | $430 |
| **Implied Return** | -8.2% |

**Interpretation:** Base case suggests Microsoft is fairly valued to slightly expensive at current market price. Valuation depends heavily on growth assumptions.

### Sensitivity (What Moves the Needle?)

| Factor | 1% Change | Impact |
|--------|-----------|--------|
| WACC | +1% → -$90/share | **Most sensitive** |
| Terminal Growth | +0.5% → +$45/share | Highly sensitive |
| Revenue Growth | +1% → +$15/share | Moderate impact |
| EBITDA Margin | +1pp → +$8/share | Modest impact |

**Key insight:** Valuation is **most sensitive to discount rate (WACC)**. Small changes in cost of capital assumptions dramatically shift value.

---

## 🛠️ Technology Stack

### Backend
- **Python 3.9+**
- **yfinance** - Real-time financial data from Yahoo Finance
- **pandas, numpy** - Data manipulation & analysis
- **statsmodels** - ARIMA time-series forecasting
- **scikit-learn** - Linear regression, ML utilities
- **matplotlib, seaborn, plotly** - Visualizations

### Frontend
- **Streamlit** - Interactive web dashboard
- **Plotly** - Interactive charts & heatmaps

### Deployment
- **GitHub** - Version control & repo hosting
- **Streamlit Cloud** - Free cloud deployment

---

## 📂 Project Structure

```
dcf-valuation/
├── dcf_dashboard.py              # Main Streamlit app (entry point)
├── dcf_dashboard_global.py       # Main Streamlit app (for universal)
├── dcf_code.py                   # DCF analysis & ML forecasting
├── requirements.txt              # Python dependencies
├── README.md                     # This file
├── .gitignore                    # Git ignore rules
├── data/
│   ├── dcf_base_case.csv        # Base case projections
│   └── dcf_valuations.csv       # Valuation summary by scenario
└── outputs/
    └── dcf_analysis.png         # Historical + forecast charts
```

---

## 🏃 Quick Start (Local Installation)

### Prerequisites
- Python 3.9 or higher
- pip (Python package manager)

### Setup

1. **Clone the repository:**
```bash
git clone https://github.com/ayush-path/dcf-valuation.git
cd dcf-valuation
```

2. **Create virtual environment:**
```bash
python -m venv dcf_env
source dcf_env/bin/activate  # macOS/Linux
# OR
dcf_env\Scripts\activate     # Windows
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Run the analysis (optional, downloads fresh data):**
```bash
python dcf_code.py
```

5. **Launch the dashboard:**
```bash
streamlit run dcf_dashboard_global.py
```

6. **Open browser:**
```
http://localhost:8501
```

---

## 📖 How to Read the Dashboard

### Metrics Section (Top)
- **Valuation (Per Share)**: DCF-calculated value for one share
- **Current Price**: Market trading price from Yahoo Finance
- **Upside/Downside**: % difference (positive = undervalued, negative = overvalued)
- **Enterprise Value**: Total value of the business
- **Equity Value**: Value available to shareholders

### Charts
1. **Revenue & FCF Forecast**: 10-year projection showing growth and cash generation
2. **Valuation Components**: Pie chart showing how much of value comes from explicit forecast vs. terminal value
3. **Sensitivity Heatmap**: Matrix showing how valuation changes with different WACC and terminal growth rates
4. **Forecast Table**: Year-by-year detailed projections

### Sidebar Parameters
- **WACC**: Adjust discount rate (affects all valuations)
- **Terminal Growth Rate**: Long-term perpetual growth assumption
- **Revenue Growth**: Explicit forecast period growth rate
- **EBITDA Margin**: Operating profitability assumption
- **Scenarios**: Pre-built Bull/Base/Bear cases or fully custom

---

## 🎯 Use Cases

### For Students
- Learn DCF valuation mechanics
- Understand how assumptions drive value
- Practice sensitivity analysis
- See ML-enhanced financial analysis in action

### For Professionals
- Quick equity research valuation
- Scenario planning & stress testing
- Assumption validation
- Teaching tool for junior analysts

---

## 💡 Key Insights & Interpretations

### What Makes This Model Different?

1. **ML-Powered Forecasting**: ARIMA + regression ensemble instead of simple linear growth
2. **Transparent & Adjustable**: Every assumption is parameterized—no black boxes
3. **Interactive**: Real-time what-if analysis without Excel recalculations
4. **Production-Ready**: Deployed publicly, handles real Yahoo Finance data
5. **Scenario Aware**: Bull/Base/Bear cases show valuation ranges, not point estimates

### When to Trust This Model

✅ **Use for:**
- Understanding valuation sensitivity to key drivers
- Educational exploration of DCF mechanics
- Scenario planning & stress testing
- Quick relative valuation benchmarking

❌ **Don't use for:**
- Making actual investment decisions
- High-stakes financial analysis (use professional analyst reports)
- Predicting short-term stock price movements
- Complete due diligence (this is one input, not all)

### Limitations & Caveats

1. **Terminal Value Risk**: 60-70% of valuation comes from terminal value (10+ years out)—small assumption changes = large value swings
2. **No Competitive Dynamics**: Model doesn't capture market share shifts or disruptive threats
3. **Historical Bias**: Revenue forecasting relies on past patterns, misses structural breaks
4. **Static WACC**: Cost of capital may change if leverage or business risk changes
5. **Data Lag**: Yahoo Finance data may be behind official SEC filings

---

## 🔍 Example Analysis: Microsoft

### Scenario Comparison

**Bull Case** (Growth accelerates, margins expand):
- Revenue growth: 11%
- EBITDA margin: 46%
- **Valuation: ~$489/share** (13% upside)
- *Assumes*: AI adoption, cloud growth, margin expansion

**Base Case** (Steady growth, stable margins):
- Revenue growth: 8%
- EBITDA margin: 42%
- **Valuation: ~$395/share** (8% downside)
- *Assumes*: Current trajectory continues

**Bear Case** (Growth slows, margin pressure):
- Revenue growth: 4%
- EBITDA margin: 38%
- **Valuation: ~$300/share** (30% downside)
- *Assumes*: Competitive pressure, slower adoption, cost inflation

### What This Tells Us

- **Valuation range:** $300–$489 depending on assumptions
- **Most likely:** $395 (base case)
- **If you bought at $430:** You're betting on bull case to break even
- **Sensitivity:** WACC changes matter more than growth rate changes

---

## 🚀 Future Enhancements

Possible improvements to the model:

- [ ] **Peer Comparison**: Valuation multiples vs. comparable companies
- [ ] **Monte Carlo Simulation**: Distribution of possible valuations (not just point estimates)
- [ ] **Segment Analysis**: Separate DCF for revenue segments (cloud, productivity, gaming)
- [ ] **Dynamic WACC**: Adjust cost of capital as leverage changes
- [ ] **Real Options**: Value of R&D, acquisitions, strategic optionality
- [ ] **Macroeconomic Links**: Sensitivity to interest rates, GDP growth, currency
- [ ] **Backtesting**: How accurate were past DCF estimates vs. actual price changes?
- [ ] **Mobile Optimization**: Better UI on phones/tablets

---

## 📚 Learning Resources

### DCF Valuation
- **"Valuation: Measuring and Managing the Value of Companies"** by Aswath Damodaran (MBA classic)
- **Khan Academy**: [Net Present Value & NPV](https://www.khanacademy.org/economics-finance-domain/finance-and-capital-markets/series/life-skills/e/present-value)
- **CFA Level I**: Equity valuation & DCF framework

### Time Series Forecasting
- **"Forecasting: Principles and Practice"** by Rob Hyndman & George Athanasopoulos ([free online](https://otexts.com/fpp2/))
- **statsmodels documentation**: [ARIMA Models](https://www.statsmodels.org/stable/tsa_arima.html)

### Python for Finance
- **"Python for Finance"** by Yves Hilpisch
- **yfinance documentation**: [GitHub Repo](https://github.com/ranaroussi/yfinance)

---

## 🔗 Links

- **Live Dashboard**: https://dcfvaluation-ayush1.streamlit.app/
- **GitHub Repository**: https://github.com/ayush-path/dcf-valuation
- **Author**: [Ayush Pallod](https://www.linkedin.com/in/ayushpallod/)

---

## 📝 License

This project is for **educational purposes only**. Use at your own risk. Not investment advice.

**Disclaimer**: This model is a learning tool and should not be used as the sole basis for investment decisions. Always consult professional financial advisors and conduct thorough due diligence.

---

## 🤝 Contributing

Found a bug? Want to suggest an improvement? 

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'Add feature'`)
4. Push to branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## 📧 Contact

Questions about the model or methodology? Reach out:

- **Email**: [ayushpallod07@gmail.com]
- **LinkedIn**: [https://www.linkedin.com/in/ayushpallod/]
---

## 🎓 About the Author

**Ayush Pallod** | M.Tech Machine Learning from IIITA

Building bridges between machine learning and quantitative finance. This DCF model showcases:
- **Financial acumen**: DCF mechanics, WACC, valuation theory
- **Technical depth**: Python, ML forecasting, Streamlit, data visualization
- **Product mindset**: End-to-end execution from analysis to deployment

Actively exploring roles in **quantitative analysis, equity research, or fintech**.

---

**⭐ If you found this useful, please star the [repository](https://github.com/ayush-path/dcf-valuation)!**

---
**Live Dashboard**: [https://dcfvaluation-ayush1.streamlit.app/](https://dcfvaluation-ayush1.streamlit.app/)