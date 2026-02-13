# 🇺🇸 US CPI Prediction Dashboard

Interactive real-time dashboard for predicting the US Consumer Price Index (CPI) using leading economic indicators.

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## 📊 Features

- **Real-time Data Integration**: Automatically scrapes latest data from:
  - Cleveland Fed Inflation Nowcast
  - Manheim Used Vehicle Value Index
  - EIA Energy Prices
  - Zillow Rent Index (ZORI)
  - ISM Manufacturing & Services Prices Paid

- **Interactive Forecasting**: Adjust prediction weights dynamically to see how different indicators affect CPI predictions

- **Historical Trend Analysis**: Visualize up to 10 years of historical data with percent change comparison

- **Automated Prediction**: Weighted average model combines multiple leading indicators for next-month CPI forecast

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. Clone the repository:
```bash
git clone https://github.com/indychung1031/usa-cpi-prediction.git
cd usa-cpi-prediction
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Run the application:
```bash
streamlit run app.py
```

4. Open your browser to `http://localhost:8501`

## 📖 Usage

### Adjusting Prediction Weights

Use the sidebar sliders to adjust how much each indicator influences the final CPI prediction:
- **Cleveland Fed Nowcast**: Current month inflation estimate
- **Manheim Index**: Used car price trends
- **Energy Prices**: Gasoline and oil price movements
- **Shelter (Rent)**: Housing cost trends
- **ISM Prices**: Manufacturing and services input costs

Weights automatically normalize to 100%.

### Viewing Historical Trends

Click the display range buttons (1-10 Years) to see historical trends:
- All indicators shown as **percent change from start**
- Red dotted line shows the forecasted CPI for next month
- Compare volatility and correlation between different indicators

### Refreshing Data

Click the **🔄 Refresh Data** button in the sidebar to fetch the latest economic data.

## 🏗️ Architecture

```
cpi-prediction/
├── app.py                 # Main Streamlit application
├── core/
│   ├── scraper.py        # Data collection from various sources
│   ├── model.py          # CPI prediction logic
│   └── utils.py          # Helper functions (weight normalization)
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 📊 Data Sources

- **FRED (Federal Reserve Economic Data)**: Historical CPI, Shelter, Used Cars, Energy, Cleveland Median CPI
- **Cleveland Fed**: Real-time inflation nowcasts
- **Manheim**: Used vehicle value index
- **EIA**: Energy Information Administration gas prices
- **Zillow**: ZORI rent index
- **ISM**: Institute for Supply Management price indices

## 🔧 Technical Details

- **Framework**: Streamlit for interactive web UI
- **Visualization**: Plotly for dynamic charts
- **Data Processing**: Pandas for time series manipulation
- **Web Scraping**: BeautifulSoup4 + Requests

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## ⚠️ Disclaimer

This tool is for educational and research purposes only. CPI predictions are estimates based on leading indicators and should not be used as the sole basis for financial decisions.

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with ❤️ using Streamlit and Python**
