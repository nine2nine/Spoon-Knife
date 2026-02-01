"""
Alert Monitor Module

This module provides background monitoring for Fibonacci support/resistance alerts.
It periodically checks all stocks in the watchlist and sends notifications
when prices are near key Fibonacci levels.

How it works:
1. Runs as a background job alongside the Telegram bot
2. Checks all watchlist stocks at a configurable interval
3. Sends Telegram messages when stocks are near support/resistance

Usage:
    The monitor is automatically started when you run the bot.
    You can also control it with commands:
    - /alerts on  - Enable automatic alerts
    - /alerts off - Disable automatic alerts
    - /alerts     - Check alert status
"""

import logging
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Dict, Set
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import (
    FIBONACCI_ALERT_THRESHOLD,
    ALERT_CHECK_INTERVAL_MINUTES,
    FIBONACCI_PERIOD,
    TELEGRAM_CHAT_ID
)
from database.db import WatchlistDB
from analysis.fibonacci import check_near_support, check_multiple_stocks

logger = logging.getLogger(__name__)


class AlertMonitor:
    """
    Monitors stocks for Fibonacci support/resistance alerts.

    This class tracks which alerts have been sent to avoid spamming
    the user with duplicate notifications.

    Attributes:
        enabled: Whether monitoring is active
        chat_id: Telegram chat ID to send alerts to
        threshold: How close (%) to trigger an alert
        interval_minutes: How often to check (minutes)
        sent_alerts: Track recently sent alerts to avoid duplicates
    """

    def __init__(self):
        """Initialize the alert monitor with settings from config."""
        self.enabled = False
        self.chat_id: Optional[str] = TELEGRAM_CHAT_ID
        self.threshold = FIBONACCI_ALERT_THRESHOLD
        self.interval_minutes = ALERT_CHECK_INTERVAL_MINUTES
        self.period = FIBONACCI_PERIOD

        # Track sent alerts: {symbol: last_alert_time}
        # This prevents sending the same alert repeatedly
        self.sent_alerts: Dict[str, datetime] = {}

        # How long to wait before re-alerting the same stock (hours)
        self.alert_cooldown_hours = 4

    def set_chat_id(self, chat_id: str):
        """
        Set the Telegram chat ID for receiving alerts.

        Args:
            chat_id: The Telegram chat ID (get from @userinfobot)
        """
        self.chat_id = chat_id
        logger.info(f"Alert monitor chat ID set to: {chat_id}")

    def enable(self):
        """Enable alert monitoring."""
        self.enabled = True
        logger.info("Alert monitoring enabled")

    def disable(self):
        """Disable alert monitoring."""
        self.enabled = False
        logger.info("Alert monitoring disabled")

    def toggle(self) -> bool:
        """Toggle monitoring on/off. Returns new state."""
        self.enabled = not self.enabled
        return self.enabled

    def should_send_alert(self, symbol: str) -> bool:
        """
        Check if we should send an alert for this symbol.

        Returns False if we recently sent an alert for this stock
        (to avoid spamming).

        Args:
            symbol: Stock symbol to check

        Returns:
            True if we should send an alert, False otherwise
        """
        symbol = symbol.upper()

        if symbol not in self.sent_alerts:
            return True

        last_alert = self.sent_alerts[symbol]
        cooldown = timedelta(hours=self.alert_cooldown_hours)

        if datetime.now() - last_alert > cooldown:
            return True

        return False

    def mark_alert_sent(self, symbol: str):
        """
        Mark that an alert was sent for this symbol.

        Args:
            symbol: Stock symbol that was alerted
        """
        self.sent_alerts[symbol.upper()] = datetime.now()

    def clear_old_alerts(self):
        """Remove expired entries from sent_alerts to prevent memory buildup."""
        cutoff = datetime.now() - timedelta(hours=self.alert_cooldown_hours * 2)
        self.sent_alerts = {
            symbol: time
            for symbol, time in self.sent_alerts.items()
            if time > cutoff
        }

    async def check_for_alerts(self) -> list:
        """
        Check all watchlist stocks for Fibonacci alerts.

        Returns:
            List of alert messages to send
        """
        if not self.enabled:
            return []

        # Get watchlist
        db = WatchlistDB()
        stocks = db.get_all_stocks()

        if not stocks:
            return []

        # Check all stocks
        alerts = check_multiple_stocks(stocks, self.threshold)

        # Filter out recently alerted stocks
        messages = []
        for alert in alerts:
            symbol = alert['symbol']

            if not self.should_send_alert(symbol):
                continue

            if alert.get('alert_message'):
                messages.append(alert['alert_message'])
                self.mark_alert_sent(symbol)

        # Cleanup old entries periodically
        self.clear_old_alerts()

        return messages

    def get_status_message(self) -> str:
        """
        Get a status message about the alert monitor.

        Returns:
            Human-readable status string
        """
        status = "🟢 Enabled" if self.enabled else "🔴 Disabled"
        chat_status = f"Chat ID: {self.chat_id}" if self.chat_id else "⚠️ No chat ID set"

        return (
            f"**Alert Monitor Status**\n\n"
            f"Status: {status}\n"
            f"Check interval: {self.interval_minutes} minutes\n"
            f"Threshold: {self.threshold}%\n"
            f"Period: {self.period}\n"
            f"{chat_status}\n\n"
            f"Cooldown: {self.alert_cooldown_hours} hours between alerts\n"
            f"Active cooldowns: {len(self.sent_alerts)} stocks"
        )


# Global monitor instance
monitor = AlertMonitor()


async def run_alert_loop(application):
    """
    Background task that periodically checks for alerts.

    This runs alongside the Telegram bot and sends messages
    when stocks are near Fibonacci levels.

    Args:
        application: The Telegram bot application
    """
    logger.info("Starting alert monitoring loop...")

    while True:
        try:
            # Wait for the check interval
            await asyncio.sleep(monitor.interval_minutes * 60)

            if not monitor.enabled:
                continue

            if not monitor.chat_id:
                logger.warning("Alert monitoring enabled but no chat ID set")
                continue

            # Check for alerts
            messages = await monitor.check_for_alerts()

            if messages:
                # Send each alert
                for message in messages:
                    try:
                        await application.bot.send_message(
                            chat_id=monitor.chat_id,
                            text=message
                        )
                        logger.info(f"Sent alert: {message[:50]}...")
                    except Exception as e:
                        logger.error(f"Failed to send alert: {e}")

                    # Small delay between messages
                    await asyncio.sleep(1)

        except asyncio.CancelledError:
            logger.info("Alert monitoring loop cancelled")
            break
        except Exception as e:
            logger.error(f"Error in alert loop: {e}")
            # Wait a bit before retrying
            await asyncio.sleep(60)


def get_monitor() -> AlertMonitor:
    """Get the global alert monitor instance."""
    return monitor
