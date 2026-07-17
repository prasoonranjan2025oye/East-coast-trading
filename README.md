# Federal Wealth Terminal & Financial Synthesizer

An AI-powered wealth management terminal and stock analysis platform. This workspace contains a Streamlit dashboard (`app.py`) with a premium glassmorphic interface, a portfolio debate and allocation engine (`engine.py`) leveraging the `google.antigravity` framework, and a CLI financial decision synthesizer (`main.py`).

## 🌟 Key Features

*   **Multi-Agent Portfolio Debate**: Simulates dialogues between three financial personas:
    *   🐻 **Bear Analyst**: Focuses on capital preservation, risk-averse strategies, and volatility hedging (Debt/FD, Gold).
    *   🐂 **Bull Analyst**: Seeks high growth, advocating for Equities (Large-Cap, Mid/Small-Cap) and Cryptocurrencies.
    *   💼 **Fund Manager (Synthesizer)**: Reconciles opposing arguments to build an optimized portfolio allocation.
*   **Interactive Streamlit Terminal (`app.py`)**:
    *   **Premium Visuals**: Custom dark-mode styling with a radial green glow, typography featuring *Plus Jakarta Sans* and *Cinzel*, and sleek glassmorphic card layouts.
    *   **Asset Allocation Builder**: Allows users to input investment amount, time horizon, risk profile, and target return to receive automated, agentic, or rule-based portfolio allocations.
    *   **Real-time Stock Data Integration**: Fetches real-time price feeds and historical metrics via Yahoo Finance or Alpha Vantage.
    *   **Monte Carlo Simulation**: Employs Geometric Brownian Motion (GBM) to simulate potential portfolio growth pathways over the specified time horizon.
    *   **Macro Scenario Stress Testing**: Evaluates portfolio behavior under economic events (e.g., market crashes, inflation spikes, or crypto runs) using LLM reasoning.
*   **SEC Earnings & Ticker Synthesizer (`main.py`)**:
    *   Downloads SEC 10-K filings using the EDGAR database (specifically the Risk Factors and Management Discussion & Analysis (MD&A) sections).
    *   Compiles structured buy/sell/hold decisions with detailed pros, cons, and confidence ratings.

---

## 📂 Project Architecture

*   [app.py](file:///c:/Users/PRASOON/Desktop/xai%20event/app.py): The main front-end entry point containing the Streamlit layout, visualization widgets, custom CSS styling, and dashboard pages.
*   [engine.py](file:///c:/Users/PRASOON/Desktop/xai%20event/engine.py): The core mathematical and agentic engine. Manages data downloads, portfolio variance/return calculations, the Multi-Agent `google.antigravity` agent config, Monte Carlo simulation path generation, and fallback logic.
*   [main.py](file:///c:/Users/PRASOON/Desktop/xai%20event/main.py): A lightweight command-line script demonstrating single-ticker analysis by debating Bull/Bear perspectives and outputting a structured financial recommendation.
*   [requirements.txt](file:///c:/Users/PRASOON/Desktop/xai%20event/requirements.txt): Python dependencies for the project.

---

## 🚀 Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Clone and Install Dependencies
Navigate to the directory and install required packages:
```bash
pip install -r requirements.txt
```

> [!NOTE]
> `main.py` utilizes the SEC EDGAR API, which requires the `edgartools` library. If it is not already installed, run:
> ```bash
> pip install edgartools
> ```

### 3. API Keys Configuration
*   **Gemini API Key**: Used by the agentic debate engine and stress test auditor. If no key is configured, the engine will gracefully fall back to a local, deterministic rule-based allocation model.
*   **Alpha Vantage API Key** (Optional): Used to download high-fidelity daily historical price data. If omitted or rate-limited, Yahoo Finance (`yfinance`) will be utilized automatically.

---

## 🖥️ How to Run

### Streamlit Web Dashboard
Launch the premium Federal Wealth Terminal dashboard:
```bash
streamlit run app.py
```

### CLI Stock Synthesizer
Run the command-line agent to analyze a specific ticker (default: AAPL):
```bash
python main.py
```

---

## 🛠️ Tech Stack & Frameworks

*   **UI Framework**: [Streamlit](https://streamlit.io/) with custom HTML/CSS embeds.
*   **Agentic Framework**: `google.antigravity` (Gemini API integration).
*   **Data Pipelines**: [yfinance](https://github.com/ranaroussi/yfinance), [edgartools](https://github.com/davedglick/edgartools).
*   **Math & Plotting**: Numpy, Pandas, Plotly.
