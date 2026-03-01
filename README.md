# Crypto Quant Toolkit

![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Status](https://img.shields.io/badge/Status-Active-success.svg)
![Focus](https://img.shields.io/badge/Focus-Quant%20Research-orange.svg)

A professional, modular Python toolkit for quantitative research workflows, covering market data ingestion, strategy prototyping, and LOF premium/discount monitoring.

---

## Overview

**Crypto Quant Toolkit** is designed as a compact but production-minded portfolio project to demonstrate core quant engineering capabilities:

- Reliable historical data pipeline using **baostock** and **pandas**
- Rule-based strategy research with a **Moving Average Crossover** backtest
- Practical market microstructure monitoring via **LOF premium/discount signals**

The project emphasizes clarity, reproducibility, and extensibility so it can evolve into a larger multi-strategy research stack.

---

## Features

### 1) Backtesting Engine (MA Crossover Demo)

- Vectorized moving-average signal generation
- Position lag handling to avoid look-ahead bias in a basic setup
- Strategy NAV, return stream, and risk metrics:
  - Total Return
  - Annualized Return
  - Annualized Volatility
  - Sharpe Ratio
  - Max Drawdown

### 2) LOF Arbitrage Monitoring (Mock)

- Simulated LOF market quote and iNAV stream
- Real-time premium/discount computation
- Threshold-based opportunity classification:
  - Potential short arbitrage (premium)
  - Potential long arbitrage (discount)

### 3) Data Pipeline

- Baostock login/query/logout workflow encapsulation
- Historical k-line retrieval for stocks/ETFs
- Cleaned and typed output ready for strategy modules

---

## Project Structure

```text
Crypto-Quant-Toolkit/
├── data/                         # Local datasets and generated outputs (ignored in git)
├── notebooks/                    # Research notebooks and exploratory analysis
├── strategies/
│   └── ma_crossover.py           # MA crossover strategy and backtest metrics
├── utils/                        # Utility modules (reserved for future expansion)
├── data_fetcher.py               # Historical market data ingestion via baostock
├── lof_arbitrage_monitor.py      # Mock LOF premium/discount monitor
├── requirements.txt              # Python dependencies
├── .gitignore                    # Ignore rules for environments/data/cache
└── README.md
```

---

## Prerequisites

- Python **3.10+**
- pip (or pipx/poetry if preferred)
- Stable internet connection for baostock data API access

---

## Installation

```bash
# 1) Clone repository
git clone https://github.com/<your-username>/Crypto-Quant-Toolkit.git
cd Crypto-Quant-Toolkit

# 2) Create virtual environment
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
# .venv\Scripts\activate    # Windows PowerShell

# 3) Install dependencies
pip install -r requirements.txt
```

---

## Usage

### A. Fetch Historical Data

```bash
python data_fetcher.py \
  --code sh.510300 \
  --start 2023-01-01 \
  --end 2024-12-31 \
  --output data/hs300_etf.csv
```

### B. Run MA Crossover Backtest

```bash
python strategies/ma_crossover.py \
  --input data/hs300_etf.csv \
  --short 5 \
  --long 20 \
  --output data/ma_backtest_result.csv
```

### C. Start LOF Premium/Discount Monitor (Mock)

```bash
python lof_arbitrage_monitor.py \
  --symbol SH501018 \
  --threshold 0.015 \
  --interval 2 \
  --rounds 10
```

---

## License

This project is licensed under the **MIT License**.

You are free to use, modify, and distribute this codebase with proper attribution.
