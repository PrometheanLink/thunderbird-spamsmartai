"""
ID Generation Utilities
Generates unique IDs with proper prefixes according to SYSTEM-CONSTANTS.md
"""

import secrets
from nanoid import generate as nanoid

from .constants import IDPrefix, Limits


def generate_email_id() -> str:
    """Generate unique email ID: eml_xxxxxxxxxxxx"""
    return f"{IDPrefix.EMAIL}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_analysis_id() -> str:
    """Generate unique analysis ID: anl_xxxxxxxxxxxx"""
    return f"{IDPrefix.ANALYSIS}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_classification_id() -> str:
    """Generate unique classification ID: cls_xxxxxxxxxxxx"""
    return f"{IDPrefix.CLASSIFICATION}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_feedback_id() -> str:
    """Generate unique feedback ID: fbk_xxxxxxxxxxxx"""
    return f"{IDPrefix.FEEDBACK}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_pattern_id() -> str:
    """Generate unique pattern ID: pat_xxxxxxxxxxxx"""
    return f"{IDPrefix.PATTERN}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_sender_id() -> str:
    """Generate unique sender ID: snd_xxxxxxxxxxxx"""
    return f"{IDPrefix.SENDER}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_action_id() -> str:
    """Generate unique action item ID: act_xxxxxxxxxxxx"""
    return f"{IDPrefix.ACTION}{nanoid(size=Limits.NANOID_LENGTH)}"


def generate_session_key() -> str:
    """Generate secure session key: ses_xxxxxxxxxxxxx..."""
    return f"{IDPrefix.SESSION}{secrets.token_urlsafe(Limits.SESSION_TOKEN_LENGTH)}"


def generate_category_id(name: str) -> str:
    """
    Generate category ID from name: cat_slug
    Example: "Finance / Billing" -> "cat_finance_billing"
    """
    slug = (
        name.lower()
        .replace(" / ", "_")
        .replace("/", "_")
        .replace(" ", "_")
        .replace("-", "_")
    )
    # Remove any non-alphanumeric characters except underscores
    slug = "".join(c for c in slug if c.isalnum() or c == "_")
    return f"{IDPrefix.CATEGORY}{slug}"
