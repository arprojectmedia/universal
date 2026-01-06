import logging
import os
from datetime import datetime

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logfile = os.path.join(LOG_DIR, f"prestige_{datetime.now().strftime('%Y%m%d')}.log")

logger = logging.getLogger("prestige")
logger.setLevel(logging.INFO)
fh = logging.FileHandler(logfile, encoding="utf-8")
formatter = logging.Formatter('%(asctime)s [%(levelname)s] %(message)s')
fh.setFormatter(formatter)
if not logger.hasHandlers():
    logger.addHandler(fh)

def log_step(step, status, duration=None, summary=None):
    msg = f"{step} - {status}"
    if duration is not None:
        msg += f" | {duration:.3f}s"
    if summary:
        msg += f" | {summary}"
    logger.info(msg)
