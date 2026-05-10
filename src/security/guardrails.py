import re

from loguru import logger


class DataGuardrail:
    """Security and Quality layer for the WebScraping pipeline."""

    @staticmethod
    def sanitize_string(text: str | None) -> str | None:
        """Removes PII (email/phone) from strings to comply with LGPD."""
        if not text:
            return text

        # Simple patterns for PII removal
        email_pattern = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
        phone_pattern = r"\(?\d{2}\)?\s?\d{4,5}-?\d{4}"

        text = re.sub(email_pattern, "[EMAIL_REDACTED]", text)
        text = re.sub(phone_pattern, "[PHONE_REDACTED]", text)
        return text

    @staticmethod
    def validate_price(price: float) -> bool:
        """Ensures the price is within a realistic range for a movie ticket."""
        # Range: R$ 1.00 to R$ 500.00 (covering promos and high-end VIP)
        if 1.0 <= price <= 500.0:
            return True

        logger.warning(f"Abnormal price detected: R$ {price}. Flagging as suspicious.")
        return False

    @staticmethod
    def circuit_breaker(current_theaters: int, total_theaters: int):
        """Stops the scraper if the failure rate is too high (Resilience)."""
        if total_theaters > 10:
            failure_rate = (total_theaters - current_theaters) / total_theaters
            if failure_rate > 0.4:
                logger.critical(
                    f"Circuit Breaker: Failure rate {failure_rate:.2%}. Stopping."
                )
                raise Exception(
                    "High failure rate detected. Possible API change or ban."
                )
