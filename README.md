# 🦖 T-Rex Analyzer - Advanced Trading Bot

Production-ready cryptocurrency trading bot with multi-timeframe analysis, AI consensus, and automated execution on Bybit.

## 🎯 Features

### Core Analysis

- **Ray T-Rex Multi-Timeframe Analysis**: Synchronized analysis across 15m, 1h, 4h timeframes
- **Pattern Recognition**: Impulse, Correction, Continuation patterns
- **Market Structure Detection**: Trend, Range, Breakout identification
- **Dynamic Support/Resistance**: Real-time SR level calculation

### AI Integration

- **Multi-AI Consensus**: OpenAI GPT-4, Claude Sonnet 4, Gemini Flash 2.0
- **Weighted Voting**: 35% OpenAI, 40% Claude, 25% Gemini
- **Confidence Validation**: Minimum 60% consensus required

### Risk Management

- **Kelly Criterion Position Sizing**: 25% Kelly fraction with 2% max risk
- **Dynamic Stop Loss/Take Profit**: Based on ATR and support/resistance
- **Leverage Control**: Max 10x with risk-adjusted sizing
- **Drawdown Protection**: Automatic position reduction on losses

### Safety Features

- **Rate Limiting**: Token bucket algorithm for all API endpoints
- **Circuit Breaker**: Auto-disable failing services
- **Duplicate Detection**: 15-minute signal deduplication window
- **Health Monitoring**: Continuous system health checks
- **Audit Logging**: SQLite-based comprehensive trade logging

### Telegram Integration

- **Signal Approval**: Manual approval/rejection via buttons
- **Real-time Notifications**: Entry, exit, profit/loss alerts
- **Admin Commands**: `/status`, `/positions`, `/performance`, `/settings`
- **Emergency Controls**: `/stop_all`, `/pause`, `/resume`

---

## 🚀 Installation

### Prerequisites

```bash
# Python 3.10+
python --version

# TA-Lib installation (Ubuntu/Debian)
wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
tar -xzf ta-lib-0.4.0-src.tar.gz
cd ta-lib/
./configure --prefix=/usr
make
sudo make install

### Setup
bash
# Clone repository
git clone https://github.com/yourusername/trex-analyzer.git
cd trex-analyzer

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env

### Environment Variables (.env)
bash
# Bybit API
BYBIT_API_KEY=your_api_key
BYBIT_API_SECRET=your_api_secret
BYBIT_TESTNET=false

# Telegram Bot
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_CHAT_ID=your_chat_id

# AI APIs
OPENAI_API_KEY=your_openai_key
ANTHROPIC_API_KEY=your_claude_key
GEMINI_API_KEY=your_gemini_key

# Optional: Glassnode
GLASSNODE_API_KEY=your_glassnode_key

# Trading Config
INITIAL_CAPITAL=10000
MAX_RISK_PER_TRADE=2.0
MAX_LEVERAGE=10

---

## 📊 Usage

### Start Bot
bash
# Production
python main.py

# With debug logging
python main.py --log-level DEBUG

# Dry-run mode (no real trades)
python main.py --dry-run

### Run Backtest
bash
python -m analysis.backtesting.run_backtest \
  --symbol BTCUSDT \
  --start-date 2024-01-01 \
  --end-date 2024-10-31 \
  --initial-capital 10000 \
  --timeframe 1h

### Run Tests
bash
# All tests
pytest tests/ -v

# With coverage
pytest tests/ --cov=. --cov-report=html

# Specific test file
pytest tests/test_integration.py -v

---

## 🔧 Configuration

### Trading Settings (`config/trading_config.json`)
json
{
  "symbols": ["BTCUSDT", "ETHUSDT", "SOLUSDT"],
  "timeframes": ["15m", "1h", "4h"],
  "scan_interval_minutes": 15,
  "risk_per_trade_percent": 2.0,
  "max_leverage": 10,
  "kelly_fraction": 0.25,
  "min_confidence": 70.0,
  "min_ai_agreement": 60.0,
  "max_open_positions": 5
}

### Telegram Commands

**User Commands:**
- `/start` - Initialize bot
- `/status` - Show current positions and equity
- `/performance` - Show trading statistics
- `/positions` - List open positions
- `/help` - Show command list

**Admin Commands:**
- `/settings` - View/update settings
- `/pause` - Pause signal generation
- `/resume` - Resume signal generation
- `/stop_all` - Close all positions (emergency)
- `/backtest` - Run historical backtest

---

## 📈 Strategy Logic

### Ray T-Rex Patterns

1. **Impulse Pattern** (Strong Trend)
   - High momentum
   - Clear higher highs/higher lows (or opposite)
   - Volume confirmation
   - **Action**: Enter with trend

2. **Correction Pattern** (Pullback)
   - Price retracement
   - Support/resistance hold
   - Divergence signals
   - **Action**: Enter at retracement levels

3. **Continuation Pattern** (Consolidation)
   - Range-bound movement
   - Volume decrease
   - Awaiting breakout
   - **Action**: Enter on breakout confirmation

### Entry Conditions
- ✅ Ray pattern detected
- ✅ AI consensus ≥ 60%
- ✅ Confidence ≥ 70%
- ✅ Risk/Reward ≥ 2.0
- ✅ No duplicate signal (15min)
- ✅ Position limit not exceeded

### Exit Conditions
- 🎯 Take Profit levels hit (partial exits: 40%, 30%, 30%)
- 🛑 Stop Loss triggered
- ⏰ Timeout (48 hours max hold)
- 🔄 Trend reversal detected

---

## 🛡️ Safety & Risk Controls

### Position Sizing
python
# Kelly Criterion with fraction
position_size = (kelly_percentage * 0.25) * account_balance

# Hard limit: 2% account risk per trade
max_loss = account_balance * 0.02
position_size = min(position_size, max_loss / stop_distance)

### Stop Loss Calculation
python
# ATR-based dynamic SL
stop_loss = entry_price - (ATR * 1.5)  # For longs

# Support-based SL (tighter)
stop_loss = max(nearest_support * 0.998, atr_stop_loss)

### Emergency Protocols
1. **Account Drawdown > 10%**: Reduce position sizes by 50%
2. **Account Drawdown > 20%**: Stop all trading, manual review required
3. **API Failures**: Circuit breaker opens, retry after cooldown
4. **Consecutive Losses (3+)**: Pause signal generation for 6 hours

---

## 📁 Project Structure


T-REX Analyzer/
├── analysis//                    # AI analyzers
│   │   ├── openai_analyzer.py
│   │   ├── claude_analyzer.py
│   │   ├── gemini_analyzer.py
│   │   └── ai_consensus.py
│   ├── backtesting/          # Backtesting engine
│   │   ├── backtest_engine.py
│   │   ├── performance_metrics.py
│   │   └── report_generator.py
│   ├── core/                 # Core analysis
│   │   ├── ray_trex.py
│   │   ├── technical_analysis.py
│   │   └── market_structure.py
│   └── strategies/           # Trading strategies
│
```
