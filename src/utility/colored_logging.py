# colored_logging.py

import logging

# ANSI color codes
COLORS = {
    'DEBUG': '\033[2;37m',   # Dim white (slightly grey)
    'INFO': '\033[37m',      # White
    'WARNING': '\033[33m',   # Yellow
    'ERROR': '\033[31m',     # Red
    'CRITICAL': '\033[35m',  # Magenta
    'IMPORTANT': '\033[1;34m'# Bold Blue
}
RESET = '\033[0m'

class ColorFormatter(logging.Formatter):
    def format(self, record):
        color = COLORS.get(record.levelname, RESET)
        message = super().format(record)
        return f"{color}{message}{RESET}"


def _setup_logging():
    # Avoid duplicate handlers if re-imported
    root = logging.getLogger()
    if any(isinstance(h, logging.StreamHandler) and isinstance(h.formatter, ColorFormatter)
           for h in root.handlers):
        return

    handler = logging.StreamHandler()
    # TODO maybe remove levelname
    handler.setFormatter(ColorFormatter("%(message)s"))
    # handler.setFormatter(ColorFormatter("[%(levelname)s] %(message)s"))

    logging.basicConfig(level=logging.DEBUG, handlers=[handler])


# Automatically configure logging on import
_setup_logging()
