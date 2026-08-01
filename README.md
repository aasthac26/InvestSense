# InvestSense (Stock Insight Dashboard)

AI-powered financial analytics dashboard with anomaly detection, technical
indicator analysis, and plain-English AI-generated insights. Supports both
US markets (via Twelve Data) and Indian markets - NSE/BSE (via Yahoo Finance).

## Features

- Autocomplete stock search by company name or ticker
- Candlestick-style price chart with volume and flagged anomalies
- Technical indicators: RSI, MACD, Bollinger Bands
- Isolation Forest anomaly detection, validated against a z-score baseline
- AI-generated plain-English trend summaries (Groq/LLaMA 3.3 70B)
- Persistent watchlist (PostgreSQL/Neon)
- Dual data-provider routing: Twelve Data for US markets, Yahoo Finance for NSE/BSE

## Stack

- **Backend**: FastAPI, SQLAlchemy, scikit-learn, pandas, Groq API
- **Frontend**: React (Vite), Recharts
- **Database**: PostgreSQL (Neon, serverless)
- **Data sources**: Twelve Data (US), Yahoo Finance/yfinance (India)

## Setup

### Backend

```bash
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows
pip install -r requirements.txt
uvicorn main:app --reload
```

Before running, create a `.env` file inside `backend/` with the following
variables (see **Environment Variables** section below).

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Environment Variables (backend/.env)

Create a `.env` file inside the `backend/` folder with:
- **GROQ_API_KEY**: from console.groq.com (free tier)
- **MARKET_DATA_API_KEY**: from twelvedata.com (free tier)
- **DATABASE_URL**: PostgreSQL connection string, e.g. from neon.tech (free tier)

## Methodology

**Feature engineering**: RSI (14-day), MACD histogram, Bollinger %B, daily
return, and volume change are computed from raw OHLCV data.

**Anomaly detection**: An Isolation Forest model (contamination=0.05, 200
estimators) flags unusual trading days based on the multivariate feature
set - chosen over simple thresholding because it can catch days that are
only unusual when multiple indicators are considered jointly.

**Validation**: Every analysis run also computes a z-score baseline
(daily return > 2.5 std deviations) and reports the agreement rate between
the two methods, providing concrete evidence for why the model adds value
over a naive approach rather than just asserting it.

**AI insights**: A plain-English summary is generated via Groq's LLaMA 3.3
70B, grounded in the actual computed numbers rather than generated freely.

## Known Limitations

- Free-tier data providers have rate limits and occasional coverage gaps
- Model trains fresh per request rather than persisting a trained model
- Contamination rate for anomaly detection is fixed, not tuned per symbol
- No user authentication / multi-user support in this scope
