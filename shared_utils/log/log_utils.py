import logging
from datetime import datetime

from pythonjsonlogger import jsonlogger


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def add_fields(self, log_record, record, message_dict):
        super(CustomJsonFormatter, self).add_fields(log_record, record, message_dict)
        if not log_record.get("timestamp"):
            now = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S.%fZ")
            log_record["timestamp"] = now
        if log_record.get("level"):
            log_record["level"] = log_record["level"].upper()
        else:
            log_record["level"] = record.levelname


def configure_logger(service, environment="local"):
    logger = logging.getLogger()

    static_fields = {
        "environment": environment,
        "service": service,
    }

    default_fields_to_keep = {"lineno", "filename", "stack_info"}

    default_fields_to_keep = set(jsonlogger.RESERVED_ATTRS) - default_fields_to_keep

    formatter = CustomJsonFormatter(
        static_fields=static_fields, reserved_attrs=default_fields_to_keep
    )

    logHandler = logging.StreamHandler()
    logHandler.setFormatter(formatter)

    logger.addHandler(logHandler)
    logger.setLevel(logging.INFO)
