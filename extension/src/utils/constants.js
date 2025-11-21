/**
 * Extension Constants
 * Source: planning/SYSTEM-CONSTANTS.md
 * ⚠️ These must stay in sync with backend constants
 */

// API Configuration
export const API_CONFIG = {
  BASE_URL: "http://127.0.0.1:8765",
  VERSION: "v1",
  TIMEOUT: 30000, // 30 seconds
};

// Client Version
export const CLIENT_VERSION = "1.0.0";

// Priority Levels
export const PRIORITY_LEVEL = {
  HIGH: "high",
  MEDIUM: "medium",
  LOW: "low",
};

// Action Types
export const ACTION_TYPE = {
  TASK: "task",
  MEETING: "meeting",
  FOLLOW_UP: "follow_up",
  DEADLINE: "deadline",
  REMINDER: "reminder",
};

// Error Codes
export const ERROR_CODE = {
  CLIENT_VERSION_INCOMPATIBLE: "client_version_incompatible",
  INVALID_REQUEST: "invalid_request",
  EMAIL_NOT_FOUND: "email_not_found",
  SESSION_EXPIRED: "session_expired",
  OLLAMA_CONNECTION_FAILED: "ollama_connection_failed",
  DB_UNAVAILABLE: "db_unavailable",
  INTERNAL_ERROR: "internal_error",
};

// UI Colors for Priority
export const PRIORITY_COLORS = {
  [PRIORITY_LEVEL.HIGH]: "#f44336",
  [PRIORITY_LEVEL.MEDIUM]: "#ff9800",
  [PRIORITY_LEVEL.LOW]: "#4caf50",
};

// UI Icons for Priority
export const PRIORITY_ICONS = {
  [PRIORITY_LEVEL.HIGH]: "⭐⭐⭐",
  [PRIORITY_LEVEL.MEDIUM]: "⭐⭐",
  [PRIORITY_LEVEL.LOW]: "⭐",
};

// Storage Keys
export const STORAGE_KEYS = {
  BACKEND_URL: "backend_url",
  SHOW_CONFIDENCE: "show_confidence",
  AUTO_CATEGORIZE: "auto_categorize",
  CACHE: "classification_cache",
};

// Cache TTL (milliseconds)
export const CACHE_TTL_MS = 60000; // 1 minute
