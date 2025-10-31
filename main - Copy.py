#!/usr/bin/env python3
"""
T-Rex Crypto Analyzer - Main Application Entry Point
===================================================

Advanced AI-powered cryptocurrency trading analysis bot
combining T-Rex strategy with multi-AI consensus.

Author: T-Rex Analyzer Team
Version: 1.0.0
License: MIT
"""

import sys
import os
import asyncio
import signal
import logging
from pathlib import Path
from datetime import datetime
from typing import Optional
import threading
import time

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Import configuration and core modules
from config.settings import Settings
from config.database_config import DatabaseConfig
from utils.logger import setup_logger
from utils.scheduler import TaskScheduler
from data.database.database import DatabaseManager

# Import core components
from analysis.core.trex_analyzer import TRexAnalyzer
from analysis.ai.ai_consensus import AIConsensus
from signals.signal_generator import SignalGenerator
from signals.signal_manager import SignalManager
from risk_management.market_conditions import MarketConditionsAnalyzer
from risk_management.fomo_detector import FOMODetector
from bot.telegram_bot import TelegramBot
from dashboard.web_app import WebApp
from learning.performance_tracker import PerformanceTracker
from learning.weekly_analyzer import WeeklyAnalyzer

# Setup logging
logger = setup_logger(__name__)


class TRexAnalyzerApp:
    """Main application class for T-Rex Crypto Analyzer"""
    
    def __init__(self, config_path: Optional[str] = None):
        """Initialize the T-Rex Analyzer application"""
        self.config = Settings(config_path)
        self.is_running = False
        self.shutdown_event = asyncio.Event()
        
        # Core components
        self.db_manager = None
        self.trex_analyzer = None
        self.ai_consensus = None
        self.signal_generator = None
        self.signal_manager = None
        self.market_analyzer = None
        self.fomo_detector = None
        self.telegram_bot = None
        self.web_app = None
        self.performance_tracker = None
        self.weekly_analyzer = None
        self.scheduler = None
        
        # Threading
        self.analysis_thread = None
        self.bot_thread = None
        self.web_thread = None
        
        logger.info("T-Rex Crypto Analyzer initialized")
    
    async def initialize_components(self):
        """Initialize all system components"""
        try:
            logger.info("Initializing T-Rex Analyzer components...")
            
            # Database setup
            self.db_manager = DatabaseManager(self.config.database)
            await self.db_manager.initialize()
            logger.info("✅ Database connection established")
            
            # Core analysis components
            self.trex_analyzer = TRexAnalyzer(self.config)
            self.ai_consensus = AIConsensus(self.config)
            logger.info("✅ Analysis engines initialized")
            
            # Signal management
            self.signal_generator = SignalGenerator(self.config)
            self.signal_manager = SignalManager(self.config)
            logger.info("✅ Signal management initialized")
            
            # Risk management
            self.market_analyzer = MarketConditionsAnalyzer(self.config)
            self.fomo_detector = FOMODetector(self.config)
            logger.info("✅ Risk management initialized")
            
            # Communication interfaces
            if self.config.telegram.enabled:
                self.telegram_bot = TelegramBot(self.config)
                await self.telegram_bot.initialize()
                logger.info("✅ Telegram bot initialized")
            
            if self.config.web_dashboard.enabled:
                self.web_app = WebApp(self.config)
                logger.info("✅ Web dashboard initialized")
            
            # Learning and performance tracking
            self.performance_tracker = PerformanceTracker(self.config)
            self.weekly_analyzer = WeeklyAnalyzer(self.config)
            logger.info("✅ Learning systems initialized")
            
            # Task scheduler
            self.scheduler = TaskScheduler(self.config)
            await self._setup_scheduled_tasks()
            logger.info("✅ Task scheduler initialized")
            
            logger.info("🚀 All components initialized successfully")
            
        except Exception as e:
            logger.error(f"❌ Component initialization failed: {e}")
            raise
    
    async def _setup_scheduled_tasks(self):
        """Setup scheduled tasks"""
        # Market analysis (every hour on the hour)
        self.scheduler.add_task(
            "market_analysis",
            self._run_market_analysis,
            cron="0 * * * *"  # Every hour
        )
        
        # Performance tracking (every 6 hours)
        self.scheduler.add_task(
            "performance_update",
            self._update_performance,
            cron="0 */6 * * *"  # Every 6 hours
        )
        
        # Weekly analysis (Sunday at midnight)
        self.scheduler.add_task(
            "weekly_analysis",
            self._run_weekly_analysis,
            cron="0 0 * * 0"  # Sunday at midnight
        )
        
        # System health check (every 15 minutes)
        self.scheduler.add_task(
            "health_check",
            self._system_health_check,
            interval=900  # 15 minutes
        )
        
        # Signal cleanup (daily at 2 AM)
        self.scheduler.add_task(
            "signal_cleanup",
            self._cleanup_old_signals,
            cron="0 2 * * *"  # Daily at 2 AM
        )
    
    async def _run_market_analysis(self):
        """Run comprehensive market analysis for all trading pairs"""
        try:
            logger.info("🔍 Starting market analysis cycle")
            start_time = time.time()
            
            # Check market conditions first
            market_conditions = await self.market_analyzer.get_current_conditions()
            fomo_analysis = await self.fomo_detector.analyze_current_fomo()
            
            # Check for blackout periods
            if self._is_blackout_period(market_conditions):
                logger.info("⏸️ Analysis paused: Blackout period detected")
                return
            
            # Analyze each trading pair
            for symbol in self.config.trading_pairs:
                try:
                    await self._analyze_symbol(symbol, market_conditions, fomo_analysis)
                except Exception as e:
                    logger.error(f"❌ Analysis failed for {symbol}: {e}")
                    continue
            
            # Update performance metrics
            await self.performance_tracker.update_cycle_performance(time.time() - start_time)
            
            logger.info(f"✅ Market analysis cycle completed in {time.time() - start_time:.2f}s")
            
        except Exception as e:
            logger.error(f"❌ Market analysis cycle failed: {e}")
    
    async def _analyze_symbol(self, symbol: str, market_conditions: dict, fomo_analysis: dict):
        """Analyze individual symbol and generate signals if appropriate"""
        try:
            logger.info(f"📊 Analyzing {symbol}")
            
            # Check if we already have an active signal for this symbol
            active_signals = await self.signal_manager.get_active_signals_for_symbol(symbol)
            if active_signals and not self._should_override_signal(active_signals[0], market_conditions):
                logger.info(f"⏭️ Skipping {symbol}: Active signal exists")
                return
            
            # Run T-Rex analysis
            trex_analysis = await self.trex_analyzer.analyze_symbol(symbol)
            
            if not trex_analysis or trex_analysis.get('quality', 0) < self.config.trading.min_signal_confidence:
                logger.info(f"⚠️ {symbol}: Analysis quality too low")
                return
            
            # Get AI consensus
            ai_consensus = await self.ai_consensus.get_consensus(symbol, trex_analysis)
            
            if not ai_consensus or ai_consensus.get('confidence', 0) < self.config.ai.consensus_threshold:
                logger.info(f"⚠️ {symbol}: AI consensus not reached")
                return
            
            # Generate signal
            signal = await self.signal_generator.generate_signal(
                symbol, trex_analysis, ai_consensus, market_conditions
            )
            
            if signal:
                # Validate and process signal
                if await self.signal_manager.validate_and_add_signal(signal):
                    logger.info(f"🎯 Signal generated for {symbol}: {signal['type'].upper()}")
                    
                    # Send to Telegram if enabled
                    if self.telegram_bot:
                        await self.telegram_bot.send_signal(signal)
                    
                    # Log signal generation
                    await self.performance_tracker.log_signal_generation(signal)
                else:
                    logger.warning(f"⚠️ Signal validation failed for {symbol}")
            
        except Exception as e:
            logger.error(f"❌ Symbol analysis failed for {symbol}: {e}")
    
    def _is_blackout_period(self, market_conditions: dict) -> bool:
        """Check if current time is in a blackout period"""
        blackout_conditions = [
            market_conditions.get('fed_meeting', False),
            market_conditions.get('interest_rate_announcement', False),
            market_conditions.get('nfp_release', False),
            market_conditions.get('high_impact_news', False)
        ]
        return any(blackout_conditions)
    
    def _should_override_signal(self, active_signal: dict, market_conditions: dict) -> bool:
        """Determine if an active signal should be overridden due to structure change"""
        # Check for significant market structure changes
        structure_change_indicators = [
            market_conditions.get('trend_reversal', False),
            market_conditions.get('major_support_break', False),
            market_conditions.get('volume_spike', False) and market_conditions.get('price_change_1h', 0) > 5
        ]
        return any(structure_change_indicators)
    
    async def _update_performance(self):
        """Update performance metrics"""
        try:
            logger.info("📊 Updating performance metrics")
            await self.performance_tracker.calculate_performance_metrics()
            logger.info("✅ Performance metrics updated")
        except Exception as e:
            logger.error(f"❌ Performance update failed: {e}")
    
    async def _run_weekly_analysis(self):
        """Run weekly analysis and optimization"""
        try:
            logger.info("📈 Running weekly analysis")
            analysis_results = await self.weekly_analyzer.run_weekly_analysis()
            
            if analysis_results.get('improvements_suggested'):
                logger.info("🔧 Applying performance improvements")
                await self._apply_improvements(analysis_results['improvements'])
            
            logger.info("✅ Weekly analysis completed")
        except Exception as e:
            logger.error(f"❌ Weekly analysis failed: {e}")
    
    async def _apply_improvements(self, improvements: list):
        """Apply suggested improvements to the system"""
        for improvement in improvements:
            try:
                improvement_type = improvement.get('type')
                if improvement_type == 'adjust_threshold':
                    # Adjust confidence thresholds
                    new_threshold = improvement.get('new_value')
                    self.config.trading.min_signal_confidence = new_threshold
                    logger.info(f"🔧 Adjusted signal confidence threshold to {new_threshold}")
                
                elif improvement_type == 'ai_weight_adjustment':
                    # Adjust AI model weights
                    await self.ai_consensus.update_model_weights(improvement.get('weights'))
                    logger.info("🔧 Updated AI model weights")
                
                # Add more improvement types as needed
                
            except Exception as e:
                logger.error(f"❌ Failed to apply improvement {improvement}: {e}")
    
    async def _system_health_check(self):
        """Perform system health check"""
        try:
            health_status = {
                'database': await self.db_manager.health_check(),
                'ai_services': await self.ai_consensus.health_check(),
                'telegram_bot': await self.telegram_bot.health_check() if self.telegram_bot else True,
                'signal_manager': await self.signal_manager.health_check()
            }
            
            failed_components = [k for k, v in health_status.items() if not v]
            
            if failed_components:
                logger.warning(f"⚠️ Health check failed for: {', '.join(failed_components)}")
                # Attempt recovery
                await self._recover_failed_components(failed_components)
            else:
                logger.debug("✅ All systems healthy")
                
        except Exception as e:
            logger.error(f"❌ Health check failed: {e}")
    
    async def _recover_failed_components(self, failed_components: list):
        """Attempt to recover failed components"""
        for component in failed_components:
            try:
                if component == 'database':
                    await self.db_manager.reconnect()
                elif component == 'ai_services':
                    await self.ai_consensus.reset_connections()
                elif component == 'telegram_bot':
                    await self.telegram_bot.reconnect()
                
                logger.info(f"🔧 Recovered component: {component}")
                
            except Exception as e:
                logger.error(f"❌ Failed to recover {component}: {e}")
    
    async def _cleanup_old_signals(self):
        """Clean up old completed signals"""
        try:
            cleaned_count = await self.signal_manager.cleanup_old_signals(days=30)
            logger.info(f"🧹 Cleaned up {cleaned_count} old signals")
        except Exception as e:
            logger.error(f"❌ Signal cleanup failed: {e}")
    
    def _setup_signal_handlers(self):
        """Setup graceful shutdown signal handlers"""
        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating graceful shutdown...")
            self.shutdown_event.set()
        
        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)
    
    async def start(self):
        """Start the T-Rex Analyzer application"""
        try:
            logger.info("🦖 Starting T-Rex Crypto Analyzer")
            
            # Initialize components
            await self.initialize_components()
            
            # Setup signal handlers
            self._setup_signal_handlers()
            
            # Start scheduler
            await self.scheduler.start()
            
            # Start Telegram bot if enabled
            if self.telegram_bot:
                self.bot_thread = threading.Thread(
                    target=lambda: asyncio.run(self.telegram_bot.start()),
                    daemon=True
                )
                self.bot_thread.start()
                logger.info("🤖 Telegram bot started")
            
            # Start web dashboard if enabled
            if self.web_app:
                self.web_thread = threading.Thread(
                    target=self.web_app.run,
                    kwargs={'host': '0.0.0.0', 'port': 8000, 'debug': False},
                    daemon=True
                )
                self.web_thread.start()
                logger.info("🌐 Web dashboard started on http://0.0.0.0:8000")
            
            self.is_running = True
            logger.info("🚀 T-Rex Crypto Analyzer is now running!")
            
            # Send startup notification
            if self.telegram_bot:
                await self.telegram_bot.send_startup_notification()
            
            # Main loop
            await self._main_loop()
            
        except Exception as e:
            logger.error(f"❌ Startup failed: {e}")
            raise
    
    async def _main_loop(self):
        """Main application loop"""
        while not self.shutdown_event.is_set():
            try:
                # Wait for shutdown signal or run periodic tasks
                await asyncio.wait_for(self.shutdown_event.wait(), timeout=60.0)
                break
                
            except asyncio.TimeoutError:
                # Periodic health check (every minute)
                if self.is_running:
                    continue
            except Exception as e:
                logger.error(f"❌ Main loop error: {e}")
                await asyncio.sleep(5)
    
    async def shutdown(self):
        """Gracefully shutdown the application"""
        try:
            logger.info("🛑 Shutting down T-Rex Crypto Analyzer...")
            self.is_running = False
            
            # Send shutdown notification
            if self.telegram_bot:
                await self.telegram_bot.send_shutdown_notification()
            
            # Stop scheduler
            if self.scheduler:
                await self.scheduler.stop()
            
            # Stop components
            if self.signal_manager:
                await self.signal_manager.shutdown()
            
            if self.db_manager:
                await self.db_manager.close()
            
            logger.info("✅ T-Rex Crypto Analyzer shut down successfully")
            
        except Exception as e:
            logger.error(f"❌ Shutdown error: {e}")


async def main():
    """Main application entry point"""
    app = None
    try:
        # Create and start application
        app = TRexAnalyzerApp()
        await app.start()
        
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)
    finally:
        if app:
            await app.shutdown()


if __name__ == "__main__":
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    # Run application
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)
