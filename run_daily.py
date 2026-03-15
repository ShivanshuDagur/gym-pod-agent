import schedule
import time
import subprocess
import logging
import sys

# Setup logging for the scheduler itself
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] Scheduler: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

def job():
    logger.info("Midnight reached! Triggering Gym Pod Agent automatically...")
    try:
        # Run agent.py with the --auto flag to bypass the y/n prompt
        result = subprocess.run(
            [sys.executable, "agent.py", "--auto"],
            cwd="/Users/dagur/ Gym-Pod-Agent/gym-pod-agent",
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            logger.info("Agent completed successfully.")
        else:
            logger.error(f"Agent failed with exit code {result.returncode}")
            logger.error(f"Error output: {result.stderr}")
            
    except Exception as e:
        logger.error(f"Failed to execute agent: {e}")

# Schedule the job every day at 00:00 (Midnight)
schedule.every().day.at("00:00").do(job)

logger.info("Scheduler started. The Gym Pod Agent will run daily at 00:00 (Midnight).")
logger.info("Press Ctrl+C to stop.")

try:
    while True:
        schedule.run_pending()
        # Sleep for a minute to save CPU cycles
        time.sleep(60)
except KeyboardInterrupt:
    logger.info("Scheduler stopped by user.")
