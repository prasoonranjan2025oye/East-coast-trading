import asyncio
import numpy as np
import pandas as pd
import yfinance as yf
import json
import requests
from typing import Dict, List, Tuple
from pydantic import BaseModel, Field
from google.antigravity import Agent, LocalAgentConfig, CapabilitiesConfig

# Define Tickers and names
TICKERS_IN = {
    "Large-Cap Equity": "NIFTYBEES.NS",
    "Mid/Small-Cap Equity": "JUNIORBEES.NS",
    "Gold": "GOLDBEES.NS",
    "Crypto": "BTC-USD",
    "Debt/FD": "FD"  # Simulated Fixed Deposit
}

TICKERS_US = {
    "Large-Cap Equity": "SPY",
    "Mid/Small-Cap Equity": "IWM",
    "Gold": "GLD",
    "Crypto": "BTC-USD",
    "Debt/FD": "SHY"  # 1-3 Yr US Treasury Bond ETF
}

class AssetAllocation(BaseModel):
    asset_class: str = Field(description="The class of the asset (e.g., 'Large-Cap Equity', 'Mid/Small-Cap Equity', 'Fixed Deposit', 'Gold', 'Crypto')")
    ticker: str = Field(description="The specific ticker or label for this asset (e.g., 'NIFTYBEES.NS', 'GOLDBEES.NS', 'BTC-USD', or 'FD')")
    weight: float = Field(description="Allocation weight as a fraction between 0.0 and 1.0. The sum of all weights MUST be exactly 1.0.")
    reason: str = Field(description="A brief explanation of why this weight is chosen.")

class PortfolioDecision(BaseModel):
    allocations: List[AssetAllocation] = Field(description="List of asset allocations.")
    debate_transcript: str = Field(description="Detailed dialogue containing [BEAR ANALYST], [BULL ANALYST] arguing, and [FUND MANAGER] synthesizing.")
    debate_summary: str = Field(description="A short 2-3 sentence summary of the debate outcome.")
    risk_level: str = Field(description="Determined risk level: Conservative, Moderate, or Aggressive.")
    expected_return_annual: float = Field(description="Expected annualized portfolio return in percentage (e.g., 12.5).")
    volatility_estimate: float = Field(description="Estimated annualized portfolio volatility in percentage (e.g., 14.2).")

def fetch_alpha_vantage_ticker(symbol: str, apikey: str) -> pd.Series:
    url = f"https://www.alphavantage.co/query?function=TIME_SERIES_DAILY&symbol={symbol}&apikey={apikey}"
    try:
        r = requests.get(url, timeout=12)
        res = r.json()
        if "Time Series (Daily)" in res:
            ts = res["Time Series (Daily)"]
            dates = []
            closes = []
            for date_str, values in ts.items():
                dates.append(pd.to_datetime(date_str))
                closes.append(float(values["4. close"]))
            series = pd.Series(closes, index=dates).sort_index()
            return series
        else:
            note = res.get("Note", res.get("Error Message", "Unknown error"))
            raise ValueError(note)
    except Exception as e:
        raise RuntimeError(f"Alpha Vantage symbol {symbol} fetch failed: {e}")

def fetch_market_data(market: str = "IN", alpha_vantage_key: str = "") -> Tuple[pd.DataFrame, Dict[str, Dict[str, float]]]:
    """
    Downloads historical data for tickers from Alpha Vantage or Yahoo Finance to estimate return & volatility.
    Falls back to high-fidelity simulated parameters if downloading fails.
    """
    tickers_map = TICKERS_IN if market == "IN" else TICKERS_US
    fallback_metrics = {}
    
    if market == "IN":
        fallback_metrics = {
            "Large-Cap Equity": {"mean": 0.14, "vol": 0.15},
            "Mid/Small-Cap Equity": {"mean": 0.18, "vol": 0.22},
            "Gold": {"mean": 0.09, "vol": 0.12},
            "Crypto": {"mean": 0.35, "vol": 0.60},
            "Debt/FD": {"mean": 0.07, "vol": 0.005}
        }
    else:
        fallback_metrics = {
            "Large-Cap Equity": {"mean": 0.11, "vol": 0.14},
            "Mid/Small-Cap Equity": {"mean": 0.13, "vol": 0.19},
            "Gold": {"mean": 0.08, "vol": 0.12},
            "Crypto": {"mean": 0.35, "vol": 0.60},
            "Debt/FD": {"mean": 0.045, "vol": 0.01}
        }

    if alpha_vantage_key:
        try:
            print("Initiating Alpha Vantage data download...")
            symbol_series = {}
            for asset, ticker in tickers_map.items():
                if ticker != "FD":
                    av_ticker = ticker
                    if ticker.endswith(".NS"):
                        av_ticker = "NSE:" + ticker[:-3]
                    
                    series = fetch_alpha_vantage_ticker(av_ticker, alpha_vantage_key)
                    symbol_series[ticker] = series
            
            adj_close = pd.DataFrame(symbol_series).dropna()
            if adj_close.empty:
                raise ValueError("Empty data returned from Alpha Vantage")
                
            daily_returns = adj_close.pct_change().dropna().copy()
            metrics = {}
            
            for asset, ticker in tickers_map.items():
                if ticker == "FD":
                    rate = 0.07 if market == "IN" else 0.045
                    metrics[asset] = {"mean": rate, "vol": 0.005}
                    daily_returns["FD"] = (rate / 252.0) + np.random.normal(0, 0.0001, size=len(daily_returns))
                else:
                    if ticker in daily_returns:
                        series = daily_returns[ticker]
                        mean_ann = float(series.mean() * 252)
                        vol_ann = float(series.std() * np.sqrt(252))
                        metrics[asset] = {"mean": mean_ann, "vol": vol_ann}
                    else:
                        metrics[asset] = fallback_metrics[asset]
                        daily_returns[ticker] = np.random.normal(fallback_metrics[asset]["mean"]/252, fallback_metrics[asset]["vol"]/np.sqrt(252), size=len(daily_returns))
            
            print("Successfully processed Alpha Vantage data.")
            return daily_returns, metrics
        except Exception as av_err:
            print(f"Alpha Vantage fetch failed ({av_err}). Falling back to Yahoo Finance.")

    try:
        # Filter out FD as it's not a market ticker
        symbol_list = [t for t in tickers_map.values() if t != "FD"]
        data = yf.download(symbol_list, period="1y", interval="1d", progress=False)
        
        if data.empty:
            raise ValueError("No data returned from yfinance")
            
        if "Adj Close" in data:
            adj_close = data["Adj Close"]
        elif "Close" in data:
            adj_close = data["Close"]
        else:
            raise ValueError("No close price found in yfinance output")
            
        # Compute daily returns
        daily_returns = adj_close.pct_change().dropna().copy()
        
        metrics = {}
        for asset, ticker in tickers_map.items():
            if ticker == "FD":
                rate = 0.07 if market == "IN" else 0.045
                metrics[asset] = {"mean": rate, "vol": 0.005}
                # Inject a stable return series for correlation
                daily_returns["FD"] = (rate / 252.0) + np.random.normal(0, 0.0001, size=len(daily_returns))
            else:
                # In case yfinance multi-index returns a Series instead of DataFrame for single tickers
                symbol_col = ticker
                if symbol_col in daily_returns:
                    series = daily_returns[symbol_col]
                    mean_ann = float(series.mean() * 252)
                    vol_ann = float(series.std() * np.sqrt(252))
                    metrics[asset] = {"mean": mean_ann, "vol": vol_ann}
                else:
                    metrics[asset] = fallback_metrics[asset]
                    daily_returns[ticker] = np.random.normal(fallback_metrics[asset]["mean"]/252, fallback_metrics[asset]["vol"]/np.sqrt(252), size=len(daily_returns))
        
        return daily_returns, metrics
    except Exception as e:
        print(f"Warning: Failed to fetch yfinance data ({e}). Using fallback parameters.")
        # Create simulated returns to avoid code failures
        num_days = 252
        dummy_data = {}
        for asset, ticker in tickers_map.items():
            mean = fallback_metrics[asset]["mean"] / 252.0
            vol = fallback_metrics[asset]["vol"] / np.sqrt(252.0)
            dummy_data[ticker] = np.random.normal(mean, vol, num_days)
        daily_returns = pd.DataFrame(dummy_data)
        return daily_returns, fallback_metrics

def compute_portfolio_metrics(weights: Dict[str, float], metrics: Dict[str, Dict[str, float]], daily_returns: pd.DataFrame, market: str) -> Tuple[float, float]:
    """
    Computes mathematical annualized portfolio expected return and covariance-adjusted volatility.
    """
    tickers_map = TICKERS_IN if market == "IN" else TICKERS_US
    
    # Portfolio expected return: simple weighted sum
    portfolio_mean = 0.0
    for asset, weight in weights.items():
        portfolio_mean += weight * metrics.get(asset, {}).get("mean", 0.0)
        
    # Portfolio volatility: w^T * Cov * w
    try:
        w_vector = []
        for col in daily_returns.columns:
            asset_found = None
            for asset, ticker in tickers_map.items():
                if col == ticker:
                    asset_found = asset
                    break
            if asset_found:
                w_vector.append(weights.get(asset_found, 0.0))
            else:
                w_vector.append(0.0)
                
        w = np.array(w_vector)
        # Covariance matrix annualized
        cov_matrix = daily_returns.cov() * 252
        portfolio_vol = np.sqrt(np.dot(w.T, np.dot(cov_matrix, w)))
    except Exception:
        # Absolute upper bound volatility fallback (assumes perfect correlation)
        portfolio_vol = sum(weights.get(asset, 0.0) * metrics.get(asset, {}).get("vol", 0.0) for asset in tickers_map)
        
    return portfolio_mean, portfolio_vol

def get_rule_based_allocation(amount: float, horizon_days: int, risk_answer: str, target_return: float, market: str, alpha_vantage_key: str = "") -> PortfolioDecision:
    """
    Deterministic rule-based portfolio allocation engine.
    Serves as a robust local fallback.
    """
    risk_clean = risk_answer.lower().strip()
    if "sell" in risk_clean:
        risk_level = "Conservative"
    elif "buy" in risk_clean:
        risk_level = "Aggressive"
    else:
        risk_level = "Moderate"
        
    # Horizon classification
    if horizon_days < 90:
        horizon_bucket = "short"
    elif horizon_days <= 365:
        horizon_bucket = "medium"
    else:
        horizon_bucket = "long"
        
    # Static allocation matrices
    matrix = {
        "short": {
            "Conservative": {"Large-Cap Equity": 0.05, "Mid/Small-Cap Equity": 0.00, "Debt/FD": 0.85, "Gold": 0.10, "Crypto": 0.00},
            "Moderate":     {"Large-Cap Equity": 0.15, "Mid/Small-Cap Equity": 0.05, "Debt/FD": 0.70, "Gold": 0.10, "Crypto": 0.00},
            "Aggressive":   {"Large-Cap Equity": 0.25, "Mid/Small-Cap Equity": 0.10, "Debt/FD": 0.50, "Gold": 0.10, "Crypto": 0.05}
        },
        "medium": {
            "Conservative": {"Large-Cap Equity": 0.15, "Mid/Small-Cap Equity": 0.05, "Debt/FD": 0.60, "Gold": 0.20, "Crypto": 0.00},
            "Moderate":     {"Large-Cap Equity": 0.35, "Mid/Small-Cap Equity": 0.15, "Debt/FD": 0.35, "Gold": 0.10, "Crypto": 0.05},
            "Aggressive":   {"Large-Cap Equity": 0.45, "Mid/Small-Cap Equity": 0.25, "Debt/FD": 0.15, "Gold": 0.05, "Crypto": 0.10}
        },
        "long": {
            "Conservative": {"Large-Cap Equity": 0.30, "Mid/Small-Cap Equity": 0.10, "Debt/FD": 0.40, "Gold": 0.20, "Crypto": 0.00},
            "Moderate":     {"Large-Cap Equity": 0.50, "Mid/Small-Cap Equity": 0.25, "Debt/FD": 0.15, "Gold": 0.05, "Crypto": 0.05},
            "Aggressive":   {"Large-Cap Equity": 0.55, "Mid/Small-Cap Equity": 0.30, "Debt/FD": 0.05, "Gold": 0.00, "Crypto": 0.10}
        }
    }
    
    weights = matrix[horizon_bucket][risk_level].copy()
    
    # Adjust for high target return - push risk up if return is ambitious and user is not conservative
    if target_return > 15.0 and risk_level != "Conservative":
        # Shift 10% from Debt/Gold to Mid/Small-Cap or Crypto
        if weights.get("Debt/FD", 0.0) >= 0.15:
            weights["Debt/FD"] -= 0.10
            weights["Mid/Small-Cap Equity"] += 0.05
            weights["Crypto"] += 0.05
            
    # Normalize weights to exactly 1.0
    w_sum = sum(weights.values())
    weights = {k: v / w_sum for k, v in weights.items()}
    
    # Get actual calculated metrics
    daily_returns, metrics = fetch_market_data(market, alpha_vantage_key)
    p_mean, p_vol = compute_portfolio_metrics(weights, metrics, daily_returns, market)
    
    tickers_map = TICKERS_IN if market == "IN" else TICKERS_US
    reasons = {
        "Large-Cap Equity": "Provides steady, index-beating growth using blue-chip equities.",
        "Mid/Small-Cap Equity": "Growth accelerator to improve target return probability, albeit with volatility.",
        "Debt/FD": "Secure anchor to ensure liquidity and yield stability over your time horizon.",
        "Gold": "Essential low-correlation safe haven to protect capital against systemic drawdowns.",
        "Crypto": "Satellite high-risk allocation for growth compounding over speculative periods."
    }
    
    allocations_list = []
    for asset, weight in weights.items():
        if weight > 0:
            allocations_list.append(AssetAllocation(
                asset_class=asset,
                ticker=tickers_map[asset],
                weight=round(weight, 3),
                reason=reasons[asset]
            ))
            
    debate_transcript = (
        f"🐻 [BEAR ANALYST]\n"
        f"\"Given the time horizon of {horizon_days} days and user's risk posture ({risk_level}), capital preservation is paramount. "
        f"We must maximize high-yield Debt/FD and Gold. Large equity drawdowns cannot be recovered in this short window. "
        f"I propose keeping high-risk assets below 10%.\"\n\n"
        f"🐂 [BULL ANALYST]\n"
        f"\"I strongly disagree. The user expects a target return of {target_return}%. Anchoring 80% in low-yield debt "
        f"virtually guarantees failing to meet their investment goal. Inflation and opportunity costs are real risks! "
        f"We need at least 50% in growth assets like Large-Cap index funds, and a speculative sleeve of crypto/small-caps to capture upside.\"\n\n"
        f"💼 [FUND MANAGER SYNTHESIS]\n"
        f"\"I have reviewed both proposals. To align with the {risk_level} risk profile while keeping the {target_return}% goal within reach, "
        f"we will compromise on the weights. We establish a {weights.get('Debt/FD', 0.0)*100:.0f}% foundation in Debt/FD for stability, "
        f"allocate {weights.get('Large-Cap Equity', 0.0)*100:.0f}% in Large-Cap index equity for inflation protection, "
        f"and allow a small {(weights.get('Crypto', 0.0) + weights.get('Mid/Small-Cap Equity', 0.0))*100:.0f}% growth sleeve. "
        f"This yields a calculated expected return of {p_mean*100:.2f}% and portfolio volatility of {p_vol*100:.2f}%.\""
    )
    
    debate_summary = f"Bear pushed for debt to protect the {horizon_days}-day horizon. Bull argued for equities/crypto to chase the {target_return}% target. Fund Manager synthesized a balanced portfolio aligned with a {risk_level} risk profile."
    
    return PortfolioDecision(
        allocations=allocations_list,
        debate_transcript=debate_transcript,
        debate_summary=debate_summary,
        risk_level=risk_level,
        expected_return_annual=round(float(p_mean * 100), 2),
        volatility_estimate=round(float(p_vol * 100), 2)
    )

def run_monte_carlo_simulation(initial_amount: float, annualized_return: float, annualized_vol: float, horizon_days: int, num_paths: int = 200) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Simulates portfolio value pathways using Geometric Brownian Motion (GBM).
    Returns (steps, worst_10pct, expected_50pct, best_90pct)
    """
    # Daily parameters
    mu_daily = (annualized_return / 100.0) / 365.0
    vol_daily = (annualized_vol / 100.0) / np.sqrt(365.0)
    
    steps = int(horizon_days)
    if steps < 5:
        steps = 5  # minimum steps for visual presentation
        
    paths = np.zeros((num_paths, steps + 1))
    paths[:, 0] = initial_amount
    
    for t in range(1, steps + 1):
        z = np.random.normal(0, 1, num_paths)
        paths[:, t] = paths[:, t-1] * np.exp((mu_daily - 0.5 * vol_daily**2) + vol_daily * z)
        
    time_steps = np.arange(steps + 1)
    worst_path = np.percentile(paths, 10, axis=0)
    expected_path = np.percentile(paths, 50, axis=0)
    best_path = np.percentile(paths, 90, axis=0)
    
    return time_steps, worst_path, expected_path, best_path

async def run_debate_allocation_agent(api_key: str, amount: float, horizon_days: int, risk_answer: str, target_return: float, market: str, alpha_vantage_key: str = "", thought_callback=None) -> Tuple[PortfolioDecision, str]:
    """
    Spawns an Antigravity agent that conducts a multi-agent debate (Bear vs Bull)
    and outputs the structured PortfolioDecision result.
    Falls back to deterministic allocation if API key is not present.
    """
    if not api_key:
        if thought_callback:
            await thought_callback("🔑 No Gemini API key provided. Activating local deterministic allocation rule engine...")
            await asyncio.sleep(1)
            await thought_callback("📊 Analyzing constraints mathematically...")
            await asyncio.sleep(1)
            await thought_callback("🤖 Simulating Bear Analyst, Bull Analyst, and Fund Manager debates...")
            await asyncio.sleep(1)
        decision = get_rule_based_allocation(amount, horizon_days, risk_answer, target_return, market, alpha_vantage_key)
        return decision, decision.debate_transcript

    if thought_callback:
        await thought_callback("📈 Downloading real historical market data...")
    daily_returns, metrics = fetch_market_data(market, alpha_vantage_key)
    
    metrics_summary = ""
    for asset, val in metrics.items():
        metrics_summary += f"- {asset}: Annual Return={val['mean']*100:.1f}%, Volatility={val['vol']*100:.1f}%\n"

    # Define Agent Configuration
    risk_level = "Moderate"
    risk_clean = risk_answer.lower()
    if "sell" in risk_clean:
        risk_level = "Conservative"
    elif "buy" in risk_clean:
        risk_level = "Aggressive"

    system_instructions = (
        "You are an elite automated Multi-Agent Portfolio Allocation Engine. "
        "Your system simulates three distinct investment roles that debate portfolio allocation:\n"
        "1. 🐻 [BEAR ANALYST] (Conservative): Prioritizes capital preservation, highly recommends low-risk instruments (Debt/FD, Gold). Warns of drawdowns.\n"
        "2. 🐂 [BULL ANALYST] (Aggressive): Prioritizes high growth. Recommends Equities (Large/Small cap) and Crypto. Warns of inflation and missed targets.\n"
        "3. 💼 [FUND MANAGER] (Synthesizer): Reviews both inputs, resolves constraints, and determines final weights.\n\n"
        "You must analyze the user's investment profile:\n"
        f"- Amount to Invest: {amount}\n"
        f"- Time Horizon: {horizon_days} Days\n"
        f"- User Risk Attitude: {risk_level} (Answered: '{risk_answer}')\n"
        f"- Target Return: {target_return}%\n"
        f"- Market Domain: {market} (INR Indian indices if 'IN', USD indices if 'US')\n\n"
        "Here are the true historical asset metrics calculated from Yahoo Finance for your review:\n"
        f"{metrics_summary}\n"
        "RULES FOR ALLOCATION:\n"
        "- Candidate assets are: Large-Cap Equity, Mid/Small-Cap Equity, Debt/FD, Gold, Crypto.\n"
        "- If risk level is Conservative, keep Crypto weight at 0% and Large-Cap + Mid/Small-Cap Equity combined below 25%.\n"
        "- If time horizon is very short (< 90 days), minimize equity/crypto volatility, keeping Debt/FD at least 50%.\n"
        "- The sum of weights across all allocations must equal EXACTLY 1.0 (100%).\n\n"
        "YOUR TASKS:\n"
        "1. Formulate a rich transcript of the debate. Write dialogue representing [BEAR ANALYST], [BULL ANALYST], and [FUND MANAGER]. Store this in 'debate_transcript'.\n"
        "2. Synthesize the debate into 'debate_summary'.\n"
        "3. Provide the list of final allocations with tickers matching the specified market, and compute realistic expected returns and volatilities.\n"
        "You MUST call the finish tool with your structured decision (PortfolioDecision schema)."
    )

    config = LocalAgentConfig(
        model="gemini-2.5-flash",
        api_key=api_key,
        system_instructions=system_instructions,
        response_schema=PortfolioDecision,
        capabilities=CapabilitiesConfig()
    )

    try:
        async with Agent(config) as agent:
            prompt = f"Conduct the debate and allocate {amount} over {horizon_days} days to hit {target_return}% in the {market} market."
            response = await agent.chat(prompt)
            
            async for thought in response.thoughts:
                if thought_callback:
                    await thought_callback(thought)
                    
            decision_dict = await response.structured_output()
            if decision_dict:
                decision = PortfolioDecision(**decision_dict)
                total_w = sum(a.weight for a in decision.allocations)
                if not np.isclose(total_w, 1.0, atol=0.01):
                    for a in decision.allocations:
                        a.weight = round(a.weight / total_w, 3)
                return decision, decision.debate_transcript
            else:
                text_resp = await response.text()
                raise ValueError(f"Agent failed to return structured decision. Raw response: {text_resp}")
    except Exception as e:
        if thought_callback:
            await thought_callback(f"⚠️ Agent call failed ({e}). Falling back to local allocation rule engine...")
            await asyncio.sleep(1)
        decision = get_rule_based_allocation(amount, horizon_days, risk_answer, target_return, market, alpha_vantage_key)
        return decision, decision.debate_transcript

async def run_scenario_stress_test(api_key: str, decision: PortfolioDecision, scenario: str, market: str) -> str:
    """
    Leverages LLM to analyze the portfolio against a specific macro scenario.
    """
    portfolio_str = "\n".join([f"- {a.asset_class} ({a.ticker}): {a.weight*100:.1f}% ({a.reason})" for a in decision.allocations])
    
    if not api_key:
        # Standard responses for scenarios if no API Key
        scen_lower = scenario.lower()
        if "covid" in scen_lower or "crash" in scen_lower:
            return (
                "Market Crash Stress Test (e.g. COVID 2020)\n\n"
                "- **Equity Impact**: Expect a -30% to -40% rapid drawdown in Large and Mid/Small cap buckets.\n"
                "- **Gold Impact**: Gold typically surges or stays stable (+10% to +15%) as a safe haven.\n"
                "- **Debt/FD Impact**: Remains 100% safe, paying the fixed rate without drawdown.\n"
                f"- **Overall Portfolio Drawdown**: Estimated maximum drawdown is limited to roughly "
                f"{-30 * sum(a.weight for a in decision.allocations if 'Equity' in a.asset_class or 'Crypto' in a.asset_class):.1f}% "
                f"due to your {sum(a.weight for a in decision.allocations if 'Debt' in a.asset_class or 'Gold' in a.asset_class)*100:.0f}% buffer in Debt/Gold."
            )
        elif "inflation" in scen_lower or "rate" in scen_lower:
            return (
                "High Inflation / Rate Hike Stress Test\n\n"
                "- **Debt/FD Impact**: Positive for new funds as yields rise, but existing fixed-rate FDs lose real purchasing power.\n"
                "- **Equity Impact**: Mixed. Value companies handle rates better; growth and tech assets experience valuation compression.\n"
                "- **Gold Impact**: Generally positive as a store of value, though higher interest rates increase the opportunity cost of holding non-yielding gold.\n"
                "- **Summary**: The portfolio is moderately hedged against inflation through Gold and Large-cap equities."
            )
        elif "crypto" in scen_lower or "bull" in scen_lower:
            crypto_weight = sum(a.weight for a in decision.allocations if "Crypto" in a.asset_class)
            if crypto_weight > 0:
                return (
                    "Crypto Bull Run Scenario\n\n"
                    f"- **Crypto Impact**: Bitcoin surges (+100% to +300%). Your {crypto_weight*100:.1f}% allocation leads to a massive boost "
                    f"adding +{150 * crypto_weight:.1f}% to your overall portfolio return.\n"
                    "- **Risk Warning**: High concentration of gains in a speculative asset. The Auditor recommends rebalancing into FDs immediately after to lock in profits."
                )
            else:
                return (
                    "Crypto Bull Run Scenario\n\n"
                    "- **Crypto Impact**: Bitcoin surges +200%. Since you have 0% allocated to Crypto, you experience 0% drawdown but miss out on this speculative spike.\n"
                    "- **Fund Manager Note**: This matches your Conservative risk profile or short horizon. The Bear Analyst confirms that skipping crypto was the right choice to protect your capital."
                )
        else:
            return f"Custom Scenario Analysis: The portfolio is balanced. High correlation assets will decline together, while FDs and Gold provide buffers. Specify a common scenario like 'COVID Crash' or 'Inflation Spike' for a detailed analysis."

    system_instructions = (
        "You are an elite financial risk auditor. "
        "You take a proposed portfolio and write a detailed stress test analysis "
        "of how it would perform under a specific economic scenario."
    )

    config = LocalAgentConfig(
        model="gemini-2.5-flash",
        api_key=api_key,
        system_instructions=system_instructions,
        capabilities=CapabilitiesConfig()
    )

    prompt = (
        f"Analyze this portfolio:\n{portfolio_str}\n\n"
        f"Under this macro scenario: '{scenario}' (Market domain: {market})\n"
        "Provide a structured, clean analysis with bullet points explaining the expected drawdown, "
        "the resilience of safe buffers, and advice on whether any rebalancing is required."
    )

    try:
        async with Agent(config) as agent:
            response = await agent.chat(prompt)
            return await response.text()
    except Exception as e:
        return f"Could not perform LLM stress test ({e}). Fallback analysis: Portfolio maintains standard diversification buffers."
