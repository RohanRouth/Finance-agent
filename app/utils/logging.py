"""Structured logging configuration.

Sensitive fields (access tokens, API keys) are automatically redacted
before log records are emitted.
"""

import logging
import re

# Fields whose values should be redacted in log output
_SENSITIVE_PATTERNS = [
    re.compile(r"(access_token[\"']?\s*[:=]\s*[\"']?)([^\s\"',}]+)", re.IGNORECASE),
    re.compile(r"(api_key[\"']?\s*[:=]\s*[\"']?)([^\s\"',}]+)", re.IGNORECASE),
    re.compile(r"(secret[\"']?\s*[:=]\s*[\"']?)([^\s\"',}]+)", re.IGNORECASE),
    re.compile(r"(password[\"']?\s*[:=]\s*[\"']?)([^\s\"',}]+)", re.IGNORECASE),
]


class RedactingFilter(logging.Filter):
    """Log filter that redacts sensitive values from log records."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = self._redact(str(record.msg))
        record.args = tuple(self._redact(str(a)) for a in (record.args or ()))
        return True

    def _redact(self, text: str) -> str:
        for pattern in _SENSITIVE_PATTERNS:
            text = pattern.sub(r"\1[REDACTED]", text)
        return text


def get_logger(name: str) -> logging.Logger:
    """Return a logger with the redacting filter applied."""
    logger = logging.getLogger(name)
    if not any(isinstance(f, RedactingFilter) for f in logger.filters):
        logger.addFilter(RedactingFilter())
    return logger
