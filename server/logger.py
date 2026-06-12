import logging

def setup_logger(name="medical_assistant"):
    
    logger = logging.getLogger(name)
    logger.setLevel(logging.DEBUG)  # See all log levels

    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    ch.setFormatter(formatter)

    if not logger.handlers:
        logger.addHandler(ch)

    return logger

logger = setup_logger() 
