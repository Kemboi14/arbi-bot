"""PII (Personally Identifiable Information) masking utilities"""

import re
from typing import Any, Dict
import structlog

logger = structlog.get_logger()


# Regex patterns for common PII
EMAIL_PATTERN = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
PHONE_PATTERN = re.compile(r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b')
SSN_PATTERN = re.compile(r'\b\d{3}-\d{2}-\d{4}\b')
CREDIT_CARD_PATTERN = re.compile(r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b')
IP_ADDRESS_PATTERN = re.compile(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b')


def mask_email(email: str) -> str:
    """Mask email address"""
    if '@' not in email:
        return email
    
    local, domain = email.split('@', 1)
    
    if len(local) <= 2:
        masked_local = '*' * len(local)
    else:
        masked_local = local[0] + '*' * (len(local) - 2) + local[-1]
    
    return f"{masked_local}@{domain}"


def mask_phone(phone: str) -> str:
    """Mask phone number"""
    # Keep last 4 digits
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 4:
        return '*' * len(phone)
    
    return '*' * (len(phone) - 4) + phone[-4:]


def mask_ssn(ssn: str) -> str:
    """Mask SSN"""
    return '***-**-' + ssn[-4:]


def mask_credit_card(card: str) -> str:
    """Mask credit card number"""
    digits = re.sub(r'\D', '', card)
    if len(digits) < 4:
        return '*' * len(card)
    
    return '*' * (len(card) - 4) + card[-4:]


def mask_ip_address(ip: str) -> str:
    """Mask IP address"""
    parts = ip.split('.')
    if len(parts) != 4:
        return ip
    
    return f"{parts[0]}.{parts[1]}.***.***.***"


def mask_string(text: str) -> str:
    """
    Mask PII in a string
    
    Args:
        text: Input text potentially containing PII
    
    Returns:
        Text with PII masked
    """
    if not text or not isinstance(text, str):
        return text
    
    masked = text
    
    # Mask emails
    masked = EMAIL_PATTERN.sub(
        lambda m: mask_email(m.group(0)),
        masked
    )
    
    # Mask phone numbers
    masked = PHONE_PATTERN.sub(
        lambda m: mask_phone(m.group(0)),
        masked
    )
    
    # Mask SSNs
    masked = SSN_PATTERN.sub(
        lambda m: mask_ssn(m.group(0)),
        masked
    )
    
    # Mask credit cards
    masked = CREDIT_CARD_PATTERN.sub(
        lambda m: mask_credit_card(m.group(0)),
        masked
    )
    
    # Mask IP addresses
    masked = IP_ADDRESS_PATTERN.sub(
        lambda m: mask_ip_address(m.group(0)),
        masked
    )
    
    return masked


def mask_pii(data: Any, fields_to_mask: list = None) -> Any:
    """
    Recursively mask PII in data structures
    
    Args:
        data: Data to mask (dict, list, str, etc.)
        fields_to_mask: Optional list of field names to always mask
    
    Returns:
        Data with PII masked
    """
    fields_to_mask = fields_to_mask or [
        'email', 'phone', 'ssn', 'credit_card', 'password',
        'api_key', 'token', 'secret', 'address'
    ]
    
    if isinstance(data, dict):
        masked_dict = {}
        for key, value in data.items():
            # Check if field name indicates PII
            if any(field in key.lower() for field in fields_to_mask):
                if isinstance(value, str):
                    masked_dict[key] = mask_string(value)
                else:
                    masked_dict[key] = '***MASKED***'
            else:
                masked_dict[key] = mask_pii(value, fields_to_mask)
        return masked_dict
    
    elif isinstance(data, list):
        return [mask_pii(item, fields_to_mask) for item in data]
    
    elif isinstance(data, str):
        return mask_string(data)
    
    else:
        return data


def create_audit_log_entry(
    action: str,
    user_id: str,
    resource: str,
    details: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Create an audit log entry with PII masked
    
    Args:
        action: Action performed
        user_id: User who performed the action
        resource: Resource affected
        details: Additional details
    
    Returns:
        Audit log entry with PII masked
    """
    from datetime import datetime
    
    entry = {
        'timestamp': datetime.utcnow().isoformat(),
        'action': action,
        'user_id': user_id,
        'resource': resource,
        'details': mask_pii(details)
    }
    
    logger.info("audit.log_created", action=action, user_id=user_id, resource=resource)
    return entry
