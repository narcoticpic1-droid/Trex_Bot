"""
main.py
Main entry point for T-Rex Analyzer trading bot.
"""

import asyncio
import logging
import signal
import sys
from datetime import datetime, timedelta
from typing import Optional

from config.config_manager import config_manager
from data.fetcher import DataFetcher
from analysis.core.ray_trex import RayTRexAnalyzer
from analysis.ai.ai_consensus import AIConsensusEngine
from bot.signal_processor import signal_processor
from bot.trade_executor import trade_executor
from bot.telegram_bot import telegram_bot
from utils.health_check import health_monitor
from utils.audit_logger import audit_logger
from utils.exceptions import GlobalErrorHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(name)s | %(message)s',
    handlers=[
        logging.FileHandler('logs/trex_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class TRexBot:
    """
    Main T-Rex trading bot controller.
    
    Orchestrates:
    - Data fetching
    - Signal generation
    - AI consensus
    - Trade execution
    - Monitoring
    """
    
    def __init__(self):
        """Initialize bot components"""
        self.running = False
        self.config = config_manager.get_trading_config()
        
        # Components
        self.data_fetcher = DataFetcher()
        self.analyzer = RayTRexAnalyzer(config_manager.settings)
        self.ai_consensus = AIConsensusEngine()
        
        # Trading config
        self.symbols = self.config.get('symbols', ['BTCUSDT', 'ETHUSDT'])
        self.timeframes = self.config.get('timeframes', ['15m', '1h', '4h'])
        self.scan_interval_minutes = self.config.get('scan_interval_minutes', 15)
        
        # State
        self.last_scan_time: Optional[datetime] = None
        
        # Register signal handlers
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        logger.info("🚀 T-Rex Bot initialized")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down gracefully...")
        self.running = False
    
    async def start(self):
        """Start the bot main loop"""
        self.running = True
        
        logger.info("=" * 60)
        logger.info("🦖 T-REX ANALYZER BOT STARTING")
        logger.info("=" * 60)
        
        # Start Telegram bot
        await telegram_bot.start()
        
        # Initial health check
        health_status = health_monitor.check_health()
        if not health_status['healthy']:
            logger.error("❌ Health check failed, cannot start bot")
            logger.error(f"Issues: {health_status['issues']}")
            return
        
        logger.info("✅ All systems healthy")
        
        # Send startup notification
        await telegram_bot.send_message(
            "🦖 **T-Rex Bot Started**\n\n"
            f"Symbols: {', '.join(self.symbols)}\n"
            f"Timeframes: {', '.join(self.timeframes)}\n"
            f"Scan interval: {self.scan_interval_minutes}m"
        )
        
        # Main loop
        while self.running:
            try:
                # Check if time to scan
                if self._should_scan():
                    await self._run_scan_cycle()
                
                # Cleanup expired signals
                signal_processor.cleanup_expired_signals()
                
                # Health check every 10 cycles
                if not hasattr(self, '_cycle_count'):
                    self._cycle_count = 0
                
                self._cycle_count += 1
                
                if self._cycle_count % 10 == 0:
                    health_status = health_monitor.check_health()
                    if not health_status['healthy']:
                        await telegram_bot.send_alert(
                            "⚠️ Health Check Warning",
                            f"Issues detected:\n" + "\n".join(f"- {issue}" for issue in health_status['issues'])
                        )
                
                # Sleep
                await asyncio.sleep(60)  # Check every minute
            
            except Exception as e:
                logger.exception(f"Error in main loop: {e}")
                await GlobalErrorHandler.handle_critical_error(
                    error=e,
                    context={'component': 'main_loop'}
                )
                
                # Don't crash, continue running
                await asyncio.sleep(60)
        
        logger.info("🛑 T-Rex Bot stopped")
        await telegram_bot.send_message("🛑 **T-Rex Bot Stopped**")
    
    def _should_scan(self) -> bool:
        """Check if it's time to run a scan"""
        if not self.last_scan_time:
            return True
        
        time_since_last = datetime.now() - self.last_scan_time
        return time_since_last >= timedelta(minutes=self.scan_interval_minutes)
    
    async def _run_scan_cycle(self):
        """Run one complete scan cycle"""
        self.last_scan_time = datetime.now()
        
        logger.info("=" * 60)
        logger.info(f"🔍 SCAN CYCLE STARTED - {self.last_scan_time}")
        logger.info("=" * 60)
        
        for symbol in self.symbols:
            try:
                await self._analyze_symbol(symbol)
            
            except Exception as e:
                logger.exception(f"Error analyzing {symbol}: {e}")
                await telegram_bot.send_alert(
                    f"Analysis Error - {symbol}",
                    str(e)
                )
        
        logger.info("=" * 60)
        logger.info("✅ SCAN CYCLE COMPLETED")
        logger.info("=" * 60)
    
    async def _analyze_symbol(self, symbol: str):
        """Analyze a single symbol"""
        logger.info(f"📊 Analyzing {symbol}...")
        
        # Step 1: Fetch multi-timeframe data
        dfs = {}
        for tf in self.timeframes:
            try:
                df = await self.data_fetcher.fetch_ohlcv(
                    symbol=symbol,
                    timeframe=tf,
                    limit=500
                )
                
                if df is not None and not df.empty:
                    dfs[tf] = df
                else:
                    logger.warning(f"No data received for {symbol} {tf}")
            
            except Exception as e:
                logger.error(f"Failed to fetch {symbol} {tf}: {e}")
        
        if not dfs:
            logger.warning(f"No data available for {symbol}, skipping")
            return
        
        # Step 2: Generate Ray T-Rex signal
        ray_signal = self.analyzer.analyze_symbol_multi(symbol, dfs)
        
        if not ray_signal:
            logger.debug(f"No signal generated for {symbol}")
            return
        
        logger.info(
            f"📈 Signal: {ray_signal.signal_type.upper()} {symbol} "
            f"(conf={ray_signal.confidence:.1f}%, patterns={ray_signal.ray_patterns})"
        )
        
        # Step 3: Get AI consensus
        payload = {
            'symbol': symbol,
            'signal': ray_signal.dict(),
            'timeframe_data': {tf: df.tail(50).to_dict() for tf, df in dfs.items()}
        }
        
        consensus = self.ai_consensus.get_consensus(payload)
        
        logger.info(
            f"🤖 AI Consensus: {consensus['consensus_signal'].upper()} "
            f"(conf={consensus['consensus_confidence']:.1f}%, "
            f"providers={consensus['provider_count']})"
        )
        
        # Step 4: Validate signal with consensus
        if not self.ai_consensus.validate_signal(ray_signal.dict(), consensus):
            logger.info(f"❌ Signal rejected by AI consensus for {symbol}")
            return
        
        # Step 5: Build trading signal
        from models.signal_models import TradingSignal
        
        trading_signal = TradingSignal(
            symbol=symbol,
            side='buy' if ray_signal.signal_type == 'long' else 'sell',
            recommendation=consensus['consensus_signal'].upper(),
            confidence=ray_signal.confidence,
            ai_agreement=consensus['consensus_confidence'],
            entry_range={
                'min': ray_signal.entry_price * 0.998,
                'max': ray_signal.entry_price * 1.002
            },
            stop_loss=ray_signal.stop_loss,
            take_profit=ray_signal.take_profit,
            leverage=ray_signal.leverage,
            risk_reward=ray_signal.risk_reward_ratio,
            timeframe=ray_signal.timeframe,
            reasoning=ray_signal.reasoning,
            technical_data={
                'trend': ray_signal.trend_direction.value,
                'structure': ray_signal.market_structure.value,
                'patterns': ray_signal.ray_patterns
            },
            timestamp=datetime.now()
        )
        
        # Step 6: Process signal
        process_result = signal_processor.process_signal(trading_signal)
        
        if not process_result['accepted']:
            logger.info(f"⛔ Signal not accepted: {process_result['reason']}")
            return
        
        # Step 7: Send to Telegram for approval
        await telegram_bot.send_signal_for_approval(trading_signal)
        
        logger.info(f"✅ Signal sent for approval: {trading_signal.id}")


async def main():
    """Main entry point"""
    bot = TRexBot()
    
    try:
        await bot.start()
    
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
