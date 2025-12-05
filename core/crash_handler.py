import sys
import traceback
import asyncio
from .logger import get_logger

logger = get_logger("crash_handler")

class CrashHandler:
    def __init__(self, client=None, owner_id=None):
        self.client = client
        self.owner_id = owner_id
        self.restart_count = 0
        self.max_restarts = 5
    
    async def handle_error(self, error: Exception, context: str = ""):
        error_msg = f"Error in {context}: {str(error)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        
        if self.client and self.owner_id:
            try:
                await self.client.send_message(
                    self.owner_id,
                    f"**Error Report**\n\n`{error_msg[:1000]}`"
                )
            except Exception as e:
                logger.error(f"Failed to send error report: {e}")
    
    async def restart_bot(self, reason: str = ""):
        if self.restart_count >= self.max_restarts:
            logger.critical("Max restart attempts reached. Stopping bot.")
            return False
        
        self.restart_count += 1
        logger.warning(f"Restarting bot (attempt {self.restart_count}): {reason}")
        
        return True
    
    def reset_restart_count(self):
        self.restart_count = 0
