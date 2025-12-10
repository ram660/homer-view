"""
Middleware to log all exceptions to a file with full traceback
"""
import logging
import traceback
from datetime import datetime

# Create file logger
error_log_file = "backend/error_trace.log"
file_handler = logging.FileHandler(error_log_file, mode='w')
file_handler.setLevel(logging.ERROR)
file_handler.setFormatter(logging.Formatter(
    '%(asctime)s - %(name)s - %(levelname)s\n%(message)s\n'
))

# Configure root logger to write to file
logging.getLogger().addHandler(file_handler)
logging.getLogger().setLevel(logging.DEBUG)

print(f"Error logging enabled: {error_log_file}")
