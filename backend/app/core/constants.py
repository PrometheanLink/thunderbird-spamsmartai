"""
System Constants
Source: planning/SYSTEM-CONSTANTS.md
⚠️ These constants are IMMUTABLE contracts. Changes require migration plans.
"""

from enum import Enum


# =============================================================================
# ID Prefixes (IMMUTABLE)
# =============================================================================

class IDPrefix:
    """ID prefixes for all entities"""
    EMAIL = "eml_"
    ANALYSIS = "anl_"
    CLASSIFICATION = "cls_"
    FEEDBACK = "fbk_"
    CATEGORY = "cat_"
    PATTERN = "pat_"
    SENDER = "snd_"
    ACTION = "act_"
    USER = "usr_"
    SESSION = "ses_"


# =============================================================================
# Enumerations (IMMUTABLE)
# =============================================================================

class PriorityLevel(str, Enum):
    """Email priority levels"""
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class ActionType(str, Enum):
    """Action item types"""
    TASK = "task"
    MEETING = "meeting"
    FOLLOW_UP = "follow_up"
    DEADLINE = "deadline"
    REMINDER = "reminder"


class ActionStatus(str, Enum):
    """Action item status"""
    PENDING = "pending"
    COMPLETED = "completed"
    DISMISSED = "dismissed"
    SNOOZED = "snoozed"


class PatternType(str, Enum):
    """Pattern types for learning"""
    SENDER_DOMAIN = "sender_domain"
    SUBJECT_KEYWORD = "subject_keyword"
    BODY_THEME = "body_theme"
    TIME_PATTERN = "time_pattern"
    CUSTOM_RULE = "custom_rule"


class ConfigType(str, Enum):
    """Configuration value types"""
    STRING = "string"
    NUMBER = "number"
    BOOLEAN = "boolean"
    JSON = "json"


# =============================================================================
# Thresholds & Limits
# =============================================================================

class Thresholds:
    """System thresholds"""
    # Spam detection
    SPAM_AUTO_BLOCK_THRESHOLD = 0.98
    SPAM_LIKELY_THRESHOLD = 0.75

    # Priority scoring
    PRIORITY_HIGH_THRESHOLD = 0.8
    PRIORITY_MEDIUM_THRESHOLD = 0.4

    # Confidence
    MIN_CONFIDENCE_FOR_AUTO_ACTION = 0.9
    MIN_CONFIDENCE_FOR_SUGGESTION = 0.7

    # Performance
    MAX_PROCESSING_TIME_MS = 2000
    WARNING_PROCESSING_TIME_MS = 1000

    # Pattern learning
    MIN_PATTERN_CONFIDENCE = 0.3
    MAX_PATTERN_CONFIDENCE = 0.95
    PATTERN_CONFIDENCE_INCREMENT = 0.05
    PATTERN_CONFIDENCE_DECREMENT = 0.03


class Limits:
    """System limits"""
    # Session
    SESSION_TTL_SECONDS = 600  # 10 minutes

    # IDs
    NANOID_LENGTH = 12
    SESSION_TOKEN_LENGTH = 32

    # Processing
    MAX_EMAIL_BODY_LENGTH = 1_000_000  # 1MB
    MAX_BATCH_SIZE = 50


class LearningConfig:
    """Machine learning configuration"""
    # Pattern confidence
    MIN_PATTERN_CONFIDENCE = Thresholds.MIN_PATTERN_CONFIDENCE
    MAX_PATTERN_CONFIDENCE = Thresholds.MAX_PATTERN_CONFIDENCE
    INITIAL_PATTERN_CONFIDENCE = 0.5
    CONFIDENCE_INCREASE = Thresholds.PATTERN_CONFIDENCE_INCREMENT
    CONFIDENCE_DECREASE = Thresholds.PATTERN_CONFIDENCE_DECREMENT

    # Pattern pruning
    MIN_MATCHES_BEFORE_PRUNING = 10
    MIN_ACCURACY_TO_KEEP = 0.4


# =============================================================================
# Error Codes (IMMUTABLE)
# =============================================================================

class ErrorCode:
    """Standardized error codes"""
    # Client errors (4xx)
    CLIENT_VERSION_INCOMPATIBLE = "client_version_incompatible"
    INVALID_REQUEST = "invalid_request"
    MISSING_REQUIRED_FIELD = "missing_required_field"
    INVALID_FIELD_VALUE = "invalid_field_value"

    # Not found (404)
    EMAIL_NOT_FOUND = "email_not_found"
    CATEGORY_NOT_FOUND = "category_not_found"
    ANALYSIS_NOT_FOUND = "analysis_not_found"

    # Gone (410)
    SESSION_EXPIRED = "session_expired"

    # Server errors (5xx)
    OLLAMA_CONNECTION_FAILED = "ollama_connection_failed"
    OLLAMA_TIMEOUT = "ollama_timeout"
    DB_UNAVAILABLE = "db_unavailable"
    DB_WRITE_FAILED = "db_write_failed"
    EMBEDDING_GENERATION_FAILED = "embedding_generation_failed"
    CLASSIFICATION_FAILED = "classification_failed"
    INTERNAL_ERROR = "internal_error"

    # Rate limiting (429)
    RATE_LIMIT_EXCEEDED = "rate_limit_exceeded"


# =============================================================================
# Default Configuration
# =============================================================================

class DefaultConfig:
    """Default configuration values"""
    # Ollama
    OLLAMA_HOST = "http://localhost:11434"
    OLLAMA_MODEL = "llama3.2"
    OLLAMA_TIMEOUT = 30

    # Embedding
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION = 384

    # Server
    SERVER_HOST = "127.0.0.1"
    SERVER_PORT = 8765

    # Database
    DB_PATH = "./data/spamsmartai.db"

    # Logging
    LOG_LEVEL = "INFO"
    LOG_PATH = "./data/logs"


# =============================================================================
# API Configuration
# =============================================================================

class APIConfig:
    """API configuration"""
    VERSION = "v1"
    BASE_PATH = f"/api/{VERSION}"
    TITLE = "Thunderbird SpamSmartAI API"
    DESCRIPTION = "Local AI-powered email management system"


# =============================================================================
# System Categories (Initial)
# =============================================================================

SYSTEM_CATEGORIES = [
    {
        "id": "cat_personal",
        "name": "Personal",
        "description": "Personal emails from friends and family",
        "color": "#4CAF50",
        "icon": "person"
    },
    {
        "id": "cat_work",
        "name": "Work",
        "description": "Work-related emails",
        "color": "#2196F3",
        "icon": "briefcase"
    },
    {
        "id": "cat_finance",
        "name": "Finance / Billing",
        "description": "Financial transactions, bills, invoices",
        "color": "#FF9800",
        "icon": "dollar-sign"
    },
    {
        "id": "cat_newsletters",
        "name": "Newsletters",
        "description": "Newsletters and subscriptions",
        "color": "#9C27B0",
        "icon": "newspaper"
    },
    {
        "id": "cat_social",
        "name": "Social Networks",
        "description": "Social media notifications",
        "color": "#E91E63",
        "icon": "users"
    },
    {
        "id": "cat_promotions",
        "name": "Promotions",
        "description": "Marketing and promotional emails",
        "color": "#FF5722",
        "icon": "tag"
    },
    {
        "id": "cat_updates",
        "name": "Updates / Notifications",
        "description": "System updates and notifications",
        "color": "#00BCD4",
        "icon": "bell"
    },
]
