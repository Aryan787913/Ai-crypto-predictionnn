import streamlit as st
import pandas as pd
import numpy as np
import requests
from datetime import datetime
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import warnings
warnings.filterwarnings("ignore")

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Cipher · Crypto Signals",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Coin list ─────────────────────────────────────────────────────────────────
COINS = {
    "BTC":   {"name": "Bitcoin",        "symbol": "BTCUSDT",   "icon": "B",  "color": "#F7931A"},
    "ETH":   {"name": "Ethereum",       "symbol": "ETHUSDT",   "icon": "E",  "color": "#627EEA"},
    "BNB":   {"name": "BNB",            "symbol": "BNBUSDT",   "icon": "B",  "color": "#F3BA2F"},
    "SOL":   {"name": "Solana",         "symbol": "SOLUSDT",   "icon": "S",  "color": "#9945FF"},
    "XRP":   {"name": "XRP",            "symbol": "XRPUSDT",   "icon": "X",  "color": "#00AAE4"},
    "ADA":   {"name": "Cardano",        "symbol": "ADAUSDT",   "icon": "A",  "color": "#0D6EFD"},
    "DOGE":  {"name": "Dogecoin",       "symbol": "DOGEUSDT",  "icon": "D",  "color": "#C2A633"},
    "AVAX":  {"name": "Avalanche",      "symbol": "AVAXUSDT",  "icon": "V",  "color": "#E84142"},
    "DOT":   {"name": "Polkadot",       "symbol": "DOTUSDT",   "icon": "P",  "color": "#E6007A"},
    "MATIC": {"name": "Polygon",        "symbol": "MATICUSDT", "icon": "M",  "color": "#8247E5"},
    "LINK":  {"name": "Chainlink",      "symbol": "LINKUSDT",  "icon": "L",  "color": "#375BD2"},
    "UNI":   {"name": "Uniswap",        "symbol": "UNIUSDT",   "icon": "U",  "color": "#FF007A"},
    "ATOM":  {"name": "Cosmos",         "symbol": "ATOMUSDT",  "icon": "C",  "color": "#6F7390"},
    "LTC":   {"name": "Litecoin",       "symbol": "LTCUSDT",   "icon": "L",  "color": "#BFBBBB"},
    "NEAR":  {"name": "NEAR Protocol",  "symbol": "NEARUSDT",  "icon": "N",  "color": "#00C08B"},
    "APT":   {"name": "Aptos",          "symbol": "APTUSDT",   "icon": "A",  "color": "#00C8FF"},
    "ARB":   {"name": "Arbitrum",       "symbol": "ARBUSDT",   "icon": "R",  "color": "#12AAFF"},
    "OP":    {"name": "Optimism",       "symbol": "OPUSDT",    "icon": "O",  "color": "#FF0420"},
    "SUI":   {"name": "Sui",            "symbol": "SUIUSDT",   "icon": "S",  "color": "#6FBCF0"},
    "INJ":   {"name": "Injective",      "symbol": "INJUSDT",   "icon": "I",  "color": "#00B2FF"},
    "TRX":   {"name": "TRON",           "symbol": "TRXUSDT",   "icon": "T",  "color": "#EF0027"},
    "XLM":   {"name": "Stellar",        "symbol": "XLMUSDT",   "icon": "X",  "color": "#3E1BDB"},
    "FIL":   {"name": "Filecoin",       "symbol": "FILUSDT",   "icon": "F",  "color": "#0090FF"},
    "SAND":  {"name": "The Sandbox",    "symbol": "SANDUSDT",  "icon": "S",  "color": "#04ADEF"},
    "MANA":  {"name": "Decentraland",   "symbol": "MANAUSDT",  "icon": "M",  "color": "#FF2D55"},
}

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
    --bg: #000;
    --card: #0f0f0f;
    --card2: #161616;
    --border: rgba(255,255,255,0.07);
    --border2: rgba(255,255,255,0.13);
    --blue: #0A84FF;
    --green: #30D158;
    --red: #FF453A;
    --amber: #FFD60A;
    --t1: rgba(255,255,255,0.93);
    --t2: rgba(255,255,255,0.45);
    --t3: rgba(255,255,255,0.22);
    --font: 'Inter', -apple-system, sans-serif;
    --mono: 'JetBrains Mono', monospace;
}
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body, .stApp { background: var(--bg) !important; font-family: var(--font) !important; color: var(--t1) !important; }
#MainMenu, footer, header, .stDeployButton { display: none !important; }
.block-container { padding: 0 !important; max-width: 100% !important; }
section[data-testid="stSidebar"] { display: none !important; }
*, div, span, p, h1, h2, h3, label { font-family: var(--font) !important; -webkit-font-smoothing: antialiased; }

.nav {
    position: sticky; top: 0; z-index: 999;
    display: flex; align-items: center; justify-content: space-between;
    padding: 0 40px; height: 60px;
    background: rgba(0,0,0,0.9); backdrop-filter: blur(20px);
    border-bottom: 1px solid var(--border);
}
.nav-logo { display: flex; align-items: center; gap: 10px; font-size: 17px; font-weight: 700; letter-spacing: -0.4px; }
.nav-logo-box { width: 30px; height: 30px; background: var(--blue); border-radius: 8px; display: flex; align-items: center; justify-content: center; font-size: 14px; color: #fff; }
.nav-right { display: flex; align-items: center; gap: 14px; }
.live-badge { display: flex; align-items: center; gap: 6px; background: rgba(48,209,88,0.1); border: 1px solid rgba(48,209,88,0.25); border-radius: 20px; padding: 5px 13px; font-size: 11px; font-weight: 600; color: var(--green); }
.dot { width: 6px; height: 6px; border-radius: 50%; background: var(--green); animation: blink 2s infinite; }
@keyframes blink { 0%,100%{opacity:1} 50%{opacity:0.3} }
.nav-time { font-family: var(--mono) !important; font-size: 11px; color: var(--t3); }

.page { padding: 28px 40px 80px; max-width: 1480px; margin: 0 auto; }
.slabel { font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: var(--t3); margin-bottom: 14px; }

.ticker-scroll { overflow-x: auto; padding-bottom: 6px; margin-bottom: 28px; }
.ticker-scroll::-webkit-scrollbar { height: 2px; }
.ticker-scroll::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.08); }
.ticker-row { display: flex; gap: 8px; min-width: max-content; }
.tc { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 12px 16px; min-width: 130px; cursor: pointer; transition: all 0.15s; flex-shrink: 0; }
.tc:hover { border-color: var(--border2); background: var(--card2); transform: translateY(-1px); }
.tc.active { border-color: rgba(10,132,255,0.55) !important; background: rgba(10,132,255,0.07) !important; }
.tc-top { display: flex; align-items: center; gap: 6px; margin-bottom: 7px; }
.tc-ico { width: 20px; height: 20px; border-radius: 5px; display: flex; align-items: center; justify-content: center; font-size: 10px; font-weight: 800; }
.tc-sym { font-size: 12px; font-weight: 700; }
.tc-price { font-size: 13px; font-weight: 600; font-family: var(--mono) !important; letter-spacing: -0.3px; margin-bottom: 3px; }
.tc-chg { font-size: 10.5px; font-weight: 500; margin-bottom: 5px; }
.up { color: var(--green); }
.dn { color: var(--red); }
.tc-sig { display: inline-block; font-size: 9px; font-weight: 800; letter-spacing: 0.07em; padding: 2px 7px; border-radius: 4px; }
.sbuy  { background: rgba(48,209,88,0.12);  color: var(--green); border: 1px solid rgba(48,209,88,0.25); }
.ssell { background: rgba(255,69,58,0.12);  color: var(--red);   border: 1px solid rgba(255,69,58,0.22); }
.shold { background: rgba(255,214,10,0.10); color: var(--amber); border: 1px solid rgba(255,214,10,0.2); }

.sig-card { background: var(--card); border: 1px solid var(--border); border-radius: 20px; padding: 32px 34px; position: relative; overflow: hidden; margin-bottom: 14px; }
.sig-card::before { content: ''; position: absolute; top: 0; left: 0; right: 0; height: 1px; }
.sc-buy::before  { background: linear-gradient(90deg, transparent, rgba(48,209,88,0.6), transparent); }
.sc-sell::before { background: linear-gradient(90deg, transparent, rgba(255,69,58,0.6), transparent); }
.sc-hold::before { background: linear-gradient(90deg, transparent, rgba(255,214,10,0.5), transparent); }
.sc-top { display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 22px; }
.sc-coin { display: flex; align-items: center; gap: 13px; }
.sc-coin-ico { width: 46px; height: 46px; border-radius: 13px; display: flex; align-items: center; justify-content: center; font-size: 18px; font-weight: 900; }
.sc-coin-name { font-size: 21px; font-weight: 750; letter-spacing: -0.4px; }
.sc-coin-sub { font-size: 11px; color: var(--t2); font-family: var(--mono) !important; margin-top: 2px; }
.sc-right { display: flex; flex-direction: column; align-items: flex-end; gap: 7px; }
.sig-badge { display: inline-flex; align-items: center; gap: 7px; padding: 9px 20px; border-radius: 11px; font-size: 19px; font-weight: 800; }
.sb-buy  { background: rgba(48,209,88,0.13);  color: var(--green); border: 1px solid rgba(48,209,88,0.3); }
.sb-sell { background: rgba(255,69,58,0.13);  color: var(--red);   border: 1px solid rgba(255,69,58,0.28); }
.sb-hold { background: rgba(255,214,10,0.10); color: var(--amber); border: 1px solid rgba(255,214,10,0.25); }
.conf-tag { display: inline-flex; align-items: center; gap: 5px; padding: 5px 12px; border-radius: 18px; font-size: 11px; font-weight: 700; }
.ch { background: rgba(10,132,255,0.12); color: var(--blue); border: 1px solid rgba(10,132,255,0.25); }
.cm { background: rgba(255,214,10,0.10); color: var(--amber); border: 1px solid rgba(255,214,10,0.2); }
.cl { background: rgba(255,255,255,0.05); color: var(--t2); border: 1px solid var(--border); }
.sc-price { font-size: 42px; font-weight: 300; letter-spacing: -2px; font-variant-numeric: tabular-nums; margin-bottom: 4px; }
.sc-reason { background: rgba(255,255,255,0.025); border: 1px solid var(--border); border-radius: 10px; padding: 13px 17px; margin-top: 20px; font-size: 13px; line-height: 1.65; color: rgba(255,255,255,0.65); }
.sc-reason b { color: var(--t1); font-weight: 600; }
.ind-row { display: flex; gap: 7px; flex-wrap: wrap; margin-top: 16px; }
.ip { display: flex; align-items: center; gap: 6px; padding: 6px 12px; border: 1px solid var(--border); border-radius: 7px; font-size: 11px; font-family: var(--mono) !important; background: rgba(255,255,255,0.025); }
.ip .il { color: var(--t3); }
.ip .iv { color: var(--t1); font-weight: 600; }
.ip-bull { border-color: rgba(48,209,88,0.22) !important; background: rgba(48,209,88,0.04) !important; }
.ip-bear { border-color: rgba(255,69,58,0.22) !important; background: rgba(255,69,58,0.04) !important; }
.ip-neut { border-color: rgba(255,214,10,0.2) !important; background: rgba(255,214,10,0.04) !important; }

.mg { display: grid; grid-template-columns: repeat(4,1fr); gap: 10px; margin-bottom: 14px; }
.mc { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 19px 21px; }
.mc:hover { border-color: var(--border2); }
.ml { font-size: 10px; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: var(--t3); margin-bottom: 8px; }
.mv { font-size: 26px; font-weight: 700; letter-spacing: -0.5px; line-height: 1; font-variant-numeric: tabular-nums; }
.ms { font-size: 11px; color: var(--t2); margin-top: 5px; }
.mg-c { color: var(--green) !important; }
.mr-c { color: var(--red) !important; }
.mb-c { color: var(--blue) !important; }
.ma-c { color: var(--amber) !important; }

.mkt-grid { display: grid; grid-template-columns: repeat(5,1fr); gap: 9px; margin-bottom: 14px; }
.mkt-c { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 15px 17px; transition: all 0.15s; }
.mkt-c:hover { border-color: var(--border2); transform: translateY(-1px); }
.mkt-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 9px; }
.mkt-left { display: flex; align-items: center; gap: 7px; }
.mkt-ico { width: 24px; height: 24px; border-radius: 6px; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; }
.mkt-sym { font-size: 12.5px; font-weight: 700; }
.mkt-price { font-size: 15px; font-weight: 600; font-family: var(--mono) !important; letter-spacing: -0.3px; margin-bottom: 3px; }
.mkt-chg { font-size: 11px; font-weight: 500; margin-bottom: 7px; }
.mkt-pills { display: flex; gap: 5px; }
.mp { padding: 3px 7px; border: 1px solid var(--border); border-radius: 5px; font-size: 10px; font-family: var(--mono) !important; color: var(--t2); background: rgba(255,255,255,0.02); }

.stTabs [data-baseweb="tab-list"] { background: transparent !important; border-bottom: 1px solid var(--border) !important; gap: 0 !important; padding: 0 !important; margin-bottom: 24px; }
.stTabs [data-baseweb="tab"] { background: transparent !important; color: var(--t2) !important; font-size: 13px !important; font-weight: 500 !important; padding: 10px 20px !important; border: none !important; border-bottom: 2px solid transparent !important; border-radius: 0 !important; transition: all 0.15s !important; }
.stTabs [aria-selected="true"] { color: var(--t1) !important; border-bottom: 2px solid var(--blue) !important; }
.stTabs [data-baseweb="tab-highlight"] { display: none !important; }
.stTabs [data-baseweb="tab-panel"] { padding: 0 !important; }

.stButton > button { background: var(--blue) !important; color: #fff !important; border: none !important; border-radius: 9px !important; font-size: 13px !important; font-weight: 600 !important; padding: 10px 22px !important; transition: all 0.15s !important; }
.stButton > button:hover { background: #0070E0 !important; transform: translateY(-1px) !important; }
.stSelectbox > div > div { background: var(--card) !important; border: 1px solid var(--border) !important; color: var(--t1) !important; border-radius: 9px !important; }
.stFileUploader > div { background: rgba(255,255,255,0.02) !important; border: 1px dashed rgba(255,255,255,0.1) !important; border-radius: 11px !important; }
.stDownloadButton > button { background: rgba(255,255,255,0.06) !important; color: var(--t1) !important; border: 1px solid var(--border2) !important; border-radius: 9px !important; font-size: 13px !important; font-weight: 500 !important; padding: 9px 20px !important; }

.note { background: rgba(255,214,10,0.04); border: 1px solid rgba(255,214,10,0.15); border-radius: 9px; padding: 10px 14px; font-size: 11.5px; color: rgba(255,214,10,0.65); margin-top: 10px; }
.bt-box { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 24px 28px; margin-bottom: 14px; }
::-webkit-scrollbar { width: 3px; height: 3px; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,0.08); border-radius: 2px; }
</style>
""", unsafe_allow_html=True)


# ── Core functions ─────────────────────────────────────────────────────────────
def fmt_price(p):
    if p == 0:   return "—"
    if p >= 100: return f"${p:,.2f}"
    if p >= 1:   return f"${p:.4f}"
    return f"${p:.6f}"

def compute_rsi(s, n=14):
    d = s.diff()
    g = d.clip(lower=0).rolling(n).mean()
    l = (-d.clip(upper=0)).rolling(n).mean()
    return 100 - 100 / (1 + g / (l + 1e-9))

def arima_trend(s):
    try:
        n = min(30, len(s))
        y = s.iloc[-n:].values
        sl = np.polyfit(np.arange(n), y, 1)[0]
        return y[-1] + sl, sl
    except Exception:
        return float(s.iloc[-1]), 0.0

def make_signal(df):
    df = df.copy().dropna()
    if len(df) < 55:
        return None
    c    = df["close"].astype(float)
    ma20 = c.rolling(20).mean().iloc[-1]
    ma50 = c.rolling(50).mean().iloc[-1]
    rsi  = compute_rsi(c).iloc[-1]
    px   = c.iloc[-1]
    prev = c.iloc[-2]
    fc, sl = arima_trend(c)
    up   = sl > 0
    pct  = abs(sl / (px + 1e-9) * 100)

    bull, br = 0, []
    bear, er = 0, []
    if px   > ma20:    bull += 1;   br.append(f"Price above MA20 ({fmt_price(ma20)})")
    if ma20 > ma50:    bull += 1;   br.append("MA20 above MA50 - Golden Cross")
    if 40 < rsi < 70:  bull += 1;   br.append(f"RSI {rsi:.1f} - healthy bullish zone")
    if up:             bull += 1;   br.append(f"ARIMA upward trend (+{pct:.3f}% slope)")
    if px   > prev:    bull += 0.5; br.append("Last candle closed green")

    if px   < ma20:    bear += 1;   er.append(f"Price below MA20 ({fmt_price(ma20)})")
    if ma20 < ma50:    bear += 1;   er.append("MA20 below MA50 - Death Cross")
    if rsi  > 70:      bear += 1;   er.append(f"RSI {rsi:.1f} - overbought")
    elif rsi < 30:     bear += 1;   er.append(f"RSI {rsi:.1f} - oversold pressure")
    if not up:         bear += 1;   er.append(f"ARIMA downward trend (-{pct:.3f}% slope)")
    if px   < prev:    bear += 0.5; er.append("Last candle closed red")

    d = bull - bear
    if   d >= 2.5:  sig = "BUY";  conf = "High" if d >= 3.5 else "Medium"; rea = br
    elif d <= -2.5: sig = "SELL"; conf = "High" if d <= -3.5 else "Medium"; rea = er
    elif abs(d) <= 1: sig = "HOLD"; conf = "Medium"; rea = (br[:1] + er[:1]) or br or er
    else:           sig = "BUY" if d > 0 else "SELL"; conf = "Low"; rea = br if d > 0 else er

    return dict(
        signal=sig, confidence=conf, price=px,
        ma20=ma20, ma50=ma50, rsi=rsi,
        arima_up=up, arima_fc=fc, arima_pct=pct,
        reason=". ".join(rea) + ".",
        bull=bull, bear=bear,
        ts=datetime.now().strftime("%Y-%m-%d %H:%M UTC"),
    )

def run_backtest(df):
    df   = df.copy().dropna()
    c    = df["close"].astype(float)
    m20  = c.rolling(20).mean()
    m50  = c.rolling(50).mean()
    rs   = compute_rsi(c)
    trades = []; in_t = False; ep = 0.0
    eq = 10000.0; pk = 10000.0; mdd = 0.0
    for i in range(55, len(df)):
        p, r, a, b = c.iloc[i], rs.iloc[i], m20.iloc[i], m50.iloc[i]
        if (p > a and a > b and 40 < r < 70) and not in_t:
            ep = p; in_t = True
        elif (p < a and a < b and (r > 65 or r < 35)) and in_t:
            pnl = (p - ep) / ep * 100
            eq *= (1 + pnl / 100)
            pk = max(pk, eq)
            mdd = max(mdd, (pk - eq) / pk * 100)
            trades.append({
                "Entry": fmt_price(ep),
                "Exit":  fmt_price(p),
                "P&L %": f"{pnl:+.2f}%",
                "Result": "Win" if pnl > 0 else "Loss",
            })
            in_t = False
    total = len(trades)
    wins  = sum(1 for t in trades if t["Result"] == "Win")
    return dict(
        total=total,
        wr=(wins / total * 100 if total else 0),
        profit=(eq - 10000) / 100,
        mdd=mdd, equity=eq,
        trades=trades[-10:],
    )

@st.cache_data(ttl=60)
def get_klines(symbol="BTCUSDT", interval="15m", limit=200):
    try:
        url  = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
        data = requests.get(url, timeout=10).json()
        if not isinstance(data, list):
            return None
        df = pd.DataFrame(data, columns=[
            "ts","open","high","low","close","volume",
            "ct","qav","n","tbbv","tbqv","ig"
        ])
        df["datetime"] = pd.to_datetime(df["ts"], unit="ms")
        for col in ["open","high","low","close","volume"]:
            df[col] = pd.to_numeric(df[col])
        return df[["datetime","open","high","low","close","volume"]]
    except Exception:
        return None

@st.cache_data(ttl=30)
def get_ticker(symbol):
    try:
        r = requests.get(
            f"https://api.binance.com/api/v3/ticker/24hr?symbol={symbol}",
            timeout=6
        ).json()
        return {"price": float(r.get("lastPrice", 0)), "change": float(r.get("priceChangePercent", 0))}
    except Exception:
        return {"price": 0, "change": 0}

def load_csv(file):
    try:
        df = pd.read_csv(file)
        df.columns = [col.strip().lower() for col in df.columns]
        if "datetime" not in df.columns and "date" in df.columns:
            df.rename(columns={"date": "datetime"}, inplace=True)
        df["datetime"] = pd.to_datetime(df["datetime"])
        for col in ["open","high","low","close","volume"]:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors="coerce")
        return df.sort_values("datetime").reset_index(drop=True)
    except Exception:
        return None

def make_chart(df):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True,
                        row_heights=[0.72, 0.28], vertical_spacing=0.02)
    fig.add_trace(go.Candlestick(
        x=df["datetime"], open=df["open"], high=df["high"],
        low=df["low"], close=df["close"],
        increasing_line_color="#30D158", decreasing_line_color="#FF453A",
        increasing_fillcolor="rgba(48,209,88,0.75)",
        decreasing_fillcolor="rgba(255,69,58,0.75)",
        line_width=1, name="Price",
    ), row=1, col=1)
    cl = df["close"].astype(float)
    fig.add_trace(go.Scatter(
        x=df["datetime"], y=cl.rolling(20).mean(), name="MA20",
        line=dict(color="rgba(10,132,255,0.9)", width=1.5),
    ), row=1, col=1)
    fig.add_trace(go.Scatter(
        x=df["datetime"], y=cl.rolling(50).mean(), name="MA50",
        line=dict(color="rgba(255,214,10,0.8)", width=1.5, dash="dot"),
    ), row=1, col=1)
    rsi = compute_rsi(cl)
    fig.add_trace(go.Scatter(
        x=df["datetime"], y=rsi, name="RSI",
        line=dict(color="rgba(10,132,255,0.65)", width=1.5),
        fill="tozeroy", fillcolor="rgba(10,132,255,0.05)",
    ), row=2, col=1)
    for lvl, col in [(70, "rgba(255,69,58,0.35)"), (30, "rgba(48,209,88,0.35)"), (50, "rgba(255,255,255,0.08)")]:
        fig.add_hline(y=lvl, line_dash="dot", line_color=col, row=2, col=1)
    ax = dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", zeroline=False,
              tickfont=dict(color="rgba(255,255,255,0.28)", size=10))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=0, r=0, t=0, b=0), height=460,
        legend=dict(bgcolor="rgba(15,15,15,0.8)", bordercolor="rgba(255,255,255,0.07)",
                    borderwidth=1, font=dict(color="rgba(255,255,255,0.45)", size=10), x=0, y=1),
        xaxis=dict(**ax, rangeslider=dict(visible=False), showspikes=True,
                   spikecolor="rgba(255,255,255,0.12)", spikethickness=1),
        yaxis=dict(**ax, side="right", tickprefix="$", tickformat=",.2f"),
        xaxis2=dict(**ax),
        yaxis2=dict(**ax, side="right", range=[0, 100]),
        hovermode="x unified",
        hoverlabel=dict(bgcolor="rgba(15,15,15,0.95)",
                        bordercolor="rgba(255,255,255,0.08)",
                        font=dict(color="white", size=11.5)),
    )
    return fig


# ── UI components ──────────────────────────────────────────────────────────────
def signal_card(sig, coin_key):
    cm   = COINS[coin_key]
    s    = sig["signal"]
    c    = sig["confidence"]
    scls = s.lower()
    ccls = {"High": "ch", "Medium": "cm", "Low": "cl"}[c]
    ico  = {"BUY": "up", "SELL": "dn", "HOLD": ""}[s]
    sarr = {"BUY": "&#8593;", "SELL": "&#8595;", "HOLD": "&#8594;"}[s]
    col  = cm["color"]
    rsi_cls = "ip-bull" if 40 < sig["rsi"] < 70 else ("ip-bear" if sig["rsi"] > 70 or sig["rsi"] < 30 else "ip-neut")

    st.markdown(f"""
    <div class="sig-card sc-{scls}">
      <div class="sc-top">
        <div class="sc-coin">
          <div class="sc-coin-ico" style="background:{col}20;border:1px solid {col}40;color:{col}">
            {cm['icon']}
          </div>
          <div>
            <div class="sc-coin-name">{cm['name']}</div>
            <div class="sc-coin-sub">{cm['symbol']} &middot; 15m &middot; {sig['ts']}</div>
          </div>
        </div>
        <div class="sc-right">
          <div class="sig-badge sb-{scls}">{sarr} {s}</div>
          <div class="conf-tag {ccls}">{"&#11044;" if c=="High" else "&#9711;" if c=="Medium" else "&#9675;"}&nbsp;{c} Confidence</div>
        </div>
      </div>
      <div class="sc-price">{fmt_price(sig['price'])}</div>
      <div class="sc-reason"><b>Analysis:</b> {sig['reason']}</div>
      <div class="ind-row">
        <div class="ip {'ip-bull' if sig['price'] > sig['ma20'] else 'ip-bear'}">
          <span class="il">MA20</span><span class="iv">{fmt_price(sig['ma20'])}</span>
        </div>
        <div class="ip {'ip-bull' if sig['ma20'] > sig['ma50'] else 'ip-bear'}">
          <span class="il">MA50</span><span class="iv">{fmt_price(sig['ma50'])}</span>
        </div>
        <div class="ip {rsi_cls}">
          <span class="il">RSI</span><span class="iv">{sig['rsi']:.1f}</span>
        </div>
        <div class="ip {'ip-bull' if sig['arima_up'] else 'ip-bear'}">
          <span class="il">ARIMA</span>
          <span class="iv">{'&#8679;' if sig['arima_up'] else '&#8681;'} {fmt_price(sig['arima_fc'])}</span>
        </div>
        <div class="ip">
          <span class="il">Bull</span>
          <span class="iv" style="color:var(--green)">{sig['bull']:.1f}</span>
        </div>
        <div class="ip">
          <span class="il">Bear</span>
          <span class="iv" style="color:var(--red)">{sig['bear']:.1f}</span>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

def bt_metrics(bt):
    w = bt["wr"]; p = bt["profit"]; d = bt["mdd"]
    st.markdown(f"""
    <div class="mg">
      <div class="mc">
        <div class="ml">Total Trades</div>
        <div class="mv mb-c">{bt['total']}</div>
        <div class="ms">Simulated entries</div>
      </div>
      <div class="mc">
        <div class="ml">Win Rate</div>
        <div class="mv {'mg-c' if w >= 55 else 'mr-c'}">{w:.1f}%</div>
        <div class="ms">Profitable trades</div>
      </div>
      <div class="mc">
        <div class="ml">Net Profit</div>
        <div class="mv {'mg-c' if p >= 0 else 'mr-c'}">{p:+.2f}%</div>
        <div class="ms">From $10,000 base</div>
      </div>
      <div class="mc">
        <div class="ml">Max Drawdown</div>
        <div class="mv mr-c">-{d:.2f}%</div>
        <div class="ms">Peak to trough</div>
      </div>
    </div>
    """, unsafe_allow_html=True)


# ── Session state ──────────────────────────────────────────────────────────────
if "coin" not in st.session_state:
    st.session_state.coin = "BTC"

# ── Nav ────────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class="nav">
  <div class="nav-logo">
    <div class="nav-logo-box">&#9889;</div>Cipher
  </div>
  <div class="nav-right">
    <div class="nav-time">{datetime.now().strftime("%d %b %Y &middot; %H:%M UTC")}</div>
    <div class="live-badge"><div class="dot"></div>Live &middot; Binance</div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown('<div class="page">', unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["&#9889;  Live Signals", "&#127760;  Market Overview", "&#128194;  CSV Analysis", "&#128202;  Backtest"])

# ═══════════════════════════════════════════════════════════════
# TAB 1 — LIVE SIGNALS
# ═══════════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="slabel">Select Coin</div>', unsafe_allow_html=True)

    top12 = list(COINS.keys())[:12]
    html  = '<div class="ticker-scroll"><div class="ticker-row">'
    for ck in top12:
        td  = get_ticker(COINS[ck]["symbol"])
        dfq = get_klines(COINS[ck]["symbol"], "15m", 70)
        sq  = make_signal(dfq) if dfq is not None and len(dfq) >= 55 else None
        sl  = sq["signal"] if sq else "—"
        sc  = {"BUY": "sbuy", "SELL": "ssell", "HOLD": "shold"}.get(sl, "shold")
        cc  = "up" if td["change"] >= 0 else "dn"
        cs  = "+" if td["change"] >= 0 else ""
        act = "active" if ck == st.session_state.coin else ""
        col = COINS[ck]["color"]
        html += f"""
        <div class="tc {act}">
          <div class="tc-top">
            <div class="tc-ico" style="background:{col}22;color:{col}">{COINS[ck]['icon']}</div>
            <span class="tc-sym">{ck}</span>
          </div>
          <div class="tc-price">{fmt_price(td['price'])}</div>
          <div class="tc-chg {cc}">{cs}{td['change']:.2f}%</div>
          <span class="tc-sig {sc}">{sl}</span>
        </div>"""
    html += "</div></div>"
    st.markdown(html, unsafe_allow_html=True)

    opts = [f"{v['icon']} {k} - {v['name']}" for k, v in COINS.items()]
    keys = list(COINS.keys())
    sel  = st.selectbox("", opts, index=keys.index(st.session_state.coin), label_visibility="collapsed")
    ck   = keys[opts.index(sel)]
    st.session_state.coin = ck

    with st.spinner(f"Analyzing {ck}..."):
        df_live = get_klines(COINS[ck]["symbol"], "15m", 200)

    if df_live is None or len(df_live) < 60:
        st.error("Could not fetch data from Binance. Check your connection or try the CSV tab.")
    else:
        sig = make_signal(df_live)
        if sig:
            st.markdown('<div class="slabel" style="margin-top:22px">Current Signal</div>', unsafe_allow_html=True)
            signal_card(sig, ck)
            st.markdown('<div class="slabel" style="margin-top:26px">Price Chart - 15m</div>', unsafe_allow_html=True)
            st.plotly_chart(make_chart(df_live), use_container_width=True,
                config={"displayModeBar": True, "displaylogo": False,
                        "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"]})
            st.markdown('<div class="note">&#9888; Educational only. Not financial advice. Past performance does not guarantee future results.</div>', unsafe_allow_html=True)

    st.markdown("<script>setTimeout(()=>window.location.reload(),60000)</script>", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# TAB 2 — MARKET OVERVIEW
# ═══════════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="slabel">Live Market - All 25 Coins</div>', unsafe_allow_html=True)

    with st.spinner("Loading all coins..."):
        all_data = {}
        for ck2, cm2 in COINS.items():
            dfx = get_klines(cm2["symbol"], "15m", 80)
            sgx = make_signal(dfx) if dfx is not None and len(dfx) >= 55 else None
            tdx = get_ticker(cm2["symbol"])
            all_data[ck2] = {"sig": sgx, "td": tdx}

    buys  = sum(1 for v in all_data.values() if v["sig"] and v["sig"]["signal"] == "BUY")
    sells = sum(1 for v in all_data.values() if v["sig"] and v["sig"]["signal"] == "SELL")
    holds = sum(1 for v in all_data.values() if v["sig"] and v["sig"]["signal"] == "HOLD")

    st.markdown(f"""
    <div class="mg" style="margin-bottom:22px">
      <div class="mc"><div class="ml">Coins Tracked</div><div class="mv mb-c">{len(COINS)}</div><div class="ms">Live Binance data</div></div>
      <div class="mc"><div class="ml">BUY Signals</div><div class="mv mg-c">{buys}</div><div class="ms">Bullish coins</div></div>
      <div class="mc"><div class="ml">SELL Signals</div><div class="mv mr-c">{sells}</div><div class="ms">Bearish coins</div></div>
      <div class="mc"><div class="ml">HOLD Signals</div><div class="mv ma-c">{holds}</div><div class="ms">Neutral coins</div></div>
    </div>
    """, unsafe_allow_html=True)

    grid = '<div class="mkt-grid">'
    for ck2, data in all_data.items():
        cm2 = COINS[ck2]; sg = data["sig"]; td = data["td"]
        s   = sg["signal"] if sg else "—"
        sc  = {"BUY": "sbuy", "SELL": "ssell", "HOLD": "shold"}.get(s, "shold")
        chg = td["change"]
        cc  = "up" if chg >= 0 else "dn"
        cs  = "+" if chg >= 0 else ""
        rv  = f"{sg['rsi']:.0f}" if sg else "—"
        cf  = sg["confidence"] if sg else "—"
        col = cm2["color"]
        grid += f"""
        <div class="mkt-c">
          <div class="mkt-top">
            <div class="mkt-left">
              <div class="mkt-ico" style="background:{col}22;color:{col}">{cm2['icon']}</div>
              <span class="mkt-sym">{ck2}</span>
            </div>
            <span class="tc-sig {sc}">{s}</span>
          </div>
          <div class="mkt-price">{fmt_price(td['price'])}</div>
          <div class="mkt-chg {cc}">{cs}{chg:.2f}% (24h)</div>
          <div class="mkt-pills">
            <span class="mp">RSI {rv}</span>
            <span class="mp">{cf}</span>
          </div>
        </div>"""
    grid += "</div>"
    st.markdown(grid, unsafe_allow_html=True)

    st.markdown('<div class="slabel" style="margin-top:26px">Full Signal Table</div>', unsafe_allow_html=True)
    rows = []
    for ck2, data in all_data.items():
        sg = data["sig"]; td = data["td"]; cm2 = COINS[ck2]
        rows.append({
            "Coin":       f"{cm2['icon']} {ck2}",
            "Name":       cm2["name"],
            "Price":      fmt_price(td["price"]),
            "24h %":      f"{'+' if td['change'] >= 0 else ''}{td['change']:.2f}%",
            "Signal":     sg["signal"] if sg else "—",
            "Confidence": sg["confidence"] if sg else "—",
            "RSI":        f"{sg['rsi']:.1f}" if sg else "—",
            "MA Cross":   ("Golden" if sg["ma20"] > sg["ma50"] else "Death") if sg else "—",
            "ARIMA":      ("Up" if sg["arima_up"] else "Down") if sg else "—",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.markdown('<div class="note">&#9888; Educational only. Not financial advice.</div>', unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════
# TAB 3 — CSV ANALYSIS
# ═══════════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="slabel">Upload Your OHLCV CSV</div>', unsafe_allow_html=True)
    uploaded = st.file_uploader("Columns: datetime, open, high, low, close, volume", type=["csv"])

    if uploaded:
        with st.spinner("Analyzing..."):
            df_csv = load_csv(uploaded)
        if df_csv is None or len(df_csv) < 60:
            st.error("Could not parse CSV. Required columns: datetime, open, high, low, close, volume")
        else:
            sg_csv = make_signal(df_csv)
            if sg_csv:
                sg_csv["ts"] = df_csv["datetime"].iloc[-1].strftime("%Y-%m-%d %H:%M") + " (CSV)"
                csv_ck = st.selectbox("Display as:", list(COINS.keys()), index=0)
                signal_card(sg_csv, csv_ck)
                st.markdown('<div class="slabel" style="margin-top:26px">Chart</div>', unsafe_allow_html=True)
                st.plotly_chart(make_chart(df_csv), use_container_width=True,
                    config={"displayModeBar": True, "displaylogo": False,
                            "modeBarButtonsToRemove": ["lasso2d", "select2d"]})
                st.markdown('<div class="note">&#9888; Educational only. Not financial advice.</div>', unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style="padding:28px;background:rgba(255,255,255,0.02);border:1px solid rgba(255,255,255,0.06);
             border-radius:13px;text-align:center;margin-top:6px">
          <div style="font-size:26px;margin-bottom:10px">&#128202;</div>
          <div style="font-size:14px;font-weight:600;margin-bottom:5px">No file uploaded yet</div>
          <div style="font-size:12px;color:rgba(255,255,255,0.3)">Upload any OHLCV CSV or download the sample below</div>
        </div>""", unsafe_allow_html=True)
        np.random.seed(42)
        dates = pd.date_range("2024-01-01", periods=200, freq="15min")
        price = 42000.0
        srows = []
        for dt in dates:
            o  = price
            cl = o * (1 + np.random.normal(0, 0.003))
            h  = max(o, cl) * (1 + abs(np.random.normal(0, 0.002)))
            l  = min(o, cl) * (1 - abs(np.random.normal(0, 0.002)))
            srows.append([dt.strftime("%Y-%m-%d %H:%M:%S"), round(o,2), round(h,2), round(l,2), round(cl,2), np.random.randint(100, 900)])
            price = cl
        sdf = pd.DataFrame(srows, columns=["datetime","open","high","low","close","volume"])
        st.markdown("<div style='margin-top:16px'></div>", unsafe_allow_html=True)
        st.download_button("Download Sample CSV", sdf.to_csv(index=False), "cipher_sample_btc.csv", "text/csv")


# ═══════════════════════════════════════════════════════════════
# TAB 4 — BACKTEST
# ═══════════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="slabel">Strategy Backtest</div>', unsafe_allow_html=True)
    st.markdown("""
    <div class="bt-box">
      <div style="font-size:14px;font-weight:700;margin-bottom:4px">Simulation Settings</div>
      <div style="font-size:11.5px;color:rgba(255,255,255,0.4)">
        Entry on BUY (MA Cross + RSI) &middot; Exit on SELL &middot; $10,000 base &middot; No fees modeled
      </div>
    </div>
    """, unsafe_allow_html=True)

    c1, c2, c3 = st.columns([2, 2, 1])
    with c1:
        bt_opts = [f"{v['icon']} {k} - {v['name']}" for k, v in COINS.items()]
        bt_sel  = st.selectbox("Coin", bt_opts, key="bt_coin")
        bt_ck   = list(COINS.keys())[bt_opts.index(bt_sel)]
    with c2:
        bt_tf = st.selectbox("Timeframe", ["15m", "1h", "4h", "1d"], key="bt_tf")
    with c3:
        st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
        run_bt = st.button("Run Backtest")

    if run_bt:
        with st.spinner(f"Running backtest on {bt_ck} {bt_tf}..."):
            df_bt = get_klines(COINS[bt_ck]["symbol"], bt_tf, 500)

        if df_bt is None or len(df_bt) < 60:
            st.error("Not enough data. Try a different coin or timeframe.")
        else:
            bt = run_backtest(df_bt)
            st.markdown('<div class="slabel" style="margin-top:8px">Performance</div>', unsafe_allow_html=True)
            bt_metrics(bt)

            if bt["trades"]:
                st.markdown('<div class="slabel" style="margin-top:22px">Last 10 Trades</div>', unsafe_allow_html=True)
                st.dataframe(pd.DataFrame(bt["trades"]), use_container_width=True, hide_index=True)

            # Equity curve
            cs2  = df_bt["close"].astype(float)
            m20x = cs2.rolling(20).mean()
            m50x = cs2.rolling(50).mean()
            rsx  = compute_rsi(cs2)
            eq_v = [10000.0]; ts_v = [df_bt["datetime"].iloc[55]]
            cur  = 10000.0; in_t2 = False; ep2 = 0.0
            for i in range(55, len(df_bt)):
                p2,r2,a2,b2 = cs2.iloc[i], rsx.iloc[i], m20x.iloc[i], m50x.iloc[i]
                if (p2 > a2 and a2 > b2 and 40 < r2 < 70) and not in_t2:
                    ep2 = p2; in_t2 = True
                elif (p2 < a2 and a2 < b2 and (r2 > 65 or r2 < 35)) and in_t2:
                    cur *= (1 + (p2 - ep2) / ep2); in_t2 = False
                eq_v.append(cur); ts_v.append(df_bt["datetime"].iloc[i])

            fig2 = go.Figure()
            fig2.add_trace(go.Scatter(
                x=ts_v, y=eq_v, name="Equity",
                line=dict(color="#0A84FF", width=2),
                fill="tozeroy", fillcolor="rgba(10,132,255,0.06)",
            ))
            fig2.add_hline(y=10000, line_dash="dot", line_color="rgba(255,255,255,0.1)")
            fig2.update_layout(
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                height=200, margin=dict(l=0, r=0, t=6, b=0), showlegend=False,
                xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", zeroline=False,
                           tickfont=dict(color="rgba(255,255,255,0.28)", size=10)),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", zeroline=False,
                           side="right", tickprefix="$", tickformat=",.0f",
                           tickfont=dict(color="rgba(255,255,255,0.28)", size=10)),
                hovermode="x unified",
                hoverlabel=dict(bgcolor="rgba(15,15,15,0.95)", font=dict(color="white", size=11)),
            )
            st.markdown('<div class="slabel" style="margin-top:22px">Equity Curve</div>', unsafe_allow_html=True)
            st.plotly_chart(fig2, use_container_width=True, config={"displaylogo": False})
            st.markdown('<div class="note">&#9888; Simulation only. No fees or slippage modeled. Not financial advice.</div>', unsafe_allow_html=True)

st.markdown("</div>", unsafe_allow_html=True)
