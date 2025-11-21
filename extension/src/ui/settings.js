/**
 * Settings Page Logic
 * Handles user preferences and configuration
 */

import { API_CONFIG, CLIENT_VERSION, STORAGE_KEYS } from "../utils/constants.js";

// Default settings
const DEFAULT_SETTINGS = {
  // Connection
  backendUrl: API_CONFIG.BASE_URL,
  apiTimeout: 30,

  // Behavior
  autoCategorize: true,
  autoMarkSpam: false,
  spamThreshold: 90,
  applyTags: false,
  applyPriorityFlags: false,

  // UI
  showConfidence: true,
  showDiagnostics: false,
  showPriorityBadge: true,
  theme: "auto",

  // Advanced
  cacheDuration: 5,
  enableLogging: false,
};

// Current settings
let settings = { ...DEFAULT_SETTINGS };

// UI Elements
const elements = {
  // Status
  statusDot: document.getElementById("status-dot"),
  statusText: document.getElementById("status-text"),

  // Tabs
  tabBtns: document.querySelectorAll(".tab-btn"),
  tabContents: document.querySelectorAll(".tab-content"),

  // Connection
  backendUrl: document.getElementById("backend-url"),
  apiTimeout: document.getElementById("api-timeout"),
  testConnectionBtn: document.getElementById("test-connection-btn"),
  connectionResult: document.getElementById("connection-result"),

  // Behavior
  autoCategorize: document.getElementById("auto-categorize"),
  autoMarkSpam: document.getElementById("auto-mark-spam"),
  spamThreshold: document.getElementById("spam-threshold"),
  spamThresholdValue: document.getElementById("spam-threshold-value"),
  applyTags: document.getElementById("apply-tags"),
  applyPriorityFlags: document.getElementById("apply-priority-flags"),

  // UI
  showConfidence: document.getElementById("show-confidence"),
  showDiagnostics: document.getElementById("show-diagnostics"),
  showPriorityBadge: document.getElementById("show-priority-badge"),
  theme: document.getElementById("theme"),

  // Advanced
  cacheDuration: document.getElementById("cache-duration"),
  enableLogging: document.getElementById("enable-logging"),
  clearCacheBtn: document.getElementById("clear-cache-btn"),
  resetSettingsBtn: document.getElementById("reset-settings-btn"),

  // Footer
  saveBtn: document.getElementById("save-btn"),
  cancelBtn: document.getElementById("cancel-btn"),
  saveNotification: document.getElementById("save-notification"),
};

/**
 * Initialize settings page
 */
async function init() {
  console.log("⚙️ Initializing settings page...");

  // Load settings
  await loadSettings();

  // Populate UI
  populateUI();

  // Setup event listeners
  setupEventListeners();

  // Check backend health
  await checkBackendHealth();

  console.log("✅ Settings page initialized");
}

/**
 * Load settings from storage
 */
async function loadSettings() {
  try {
    const stored = await messenger.storage.local.get("settings");
    if (stored.settings) {
      settings = { ...DEFAULT_SETTINGS, ...stored.settings };
      console.log("Loaded settings:", settings);
    }
  } catch (error) {
    console.error("Failed to load settings:", error);
  }
}

/**
 * Save settings to storage
 */
async function saveSettings() {
  try {
    await messenger.storage.local.set({ settings });
    console.log("Settings saved:", settings);
    showNotification("Settings saved successfully!");
    return true;
  } catch (error) {
    console.error("Failed to save settings:", error);
    alert("Failed to save settings: " + error.message);
    return false;
  }
}

/**
 * Populate UI with current settings
 */
function populateUI() {
  // Connection
  elements.backendUrl.value = settings.backendUrl;
  elements.apiTimeout.value = settings.apiTimeout;

  // Behavior
  elements.autoCategorize.checked = settings.autoCategorize;
  elements.autoMarkSpam.checked = settings.autoMarkSpam;
  elements.spamThreshold.value = settings.spamThreshold;
  elements.spamThresholdValue.textContent = settings.spamThreshold + "%";
  elements.applyTags.checked = settings.applyTags;
  elements.applyPriorityFlags.checked = settings.applyPriorityFlags;

  // UI
  elements.showConfidence.checked = settings.showConfidence;
  elements.showDiagnostics.checked = settings.showDiagnostics;
  elements.showPriorityBadge.checked = settings.showPriorityBadge;
  elements.theme.value = settings.theme;

  // Advanced
  elements.cacheDuration.value = settings.cacheDuration;
  elements.enableLogging.checked = settings.enableLogging;
}

/**
 * Read settings from UI
 */
function readUI() {
  // Connection
  settings.backendUrl = elements.backendUrl.value.trim();
  settings.apiTimeout = parseInt(elements.apiTimeout.value);

  // Behavior
  settings.autoCategorize = elements.autoCategorize.checked;
  settings.autoMarkSpam = elements.autoMarkSpam.checked;
  settings.spamThreshold = parseInt(elements.spamThreshold.value);
  settings.applyTags = elements.applyTags.checked;
  settings.applyPriorityFlags = elements.applyPriorityFlags.checked;

  // UI
  settings.showConfidence = elements.showConfidence.checked;
  settings.showDiagnostics = elements.showDiagnostics.checked;
  settings.showPriorityBadge = elements.showPriorityBadge.checked;
  settings.theme = elements.theme.value;

  // Advanced
  settings.cacheDuration = parseInt(elements.cacheDuration.value);
  settings.enableLogging = elements.enableLogging.checked;
}

/**
 * Setup event listeners
 */
function setupEventListeners() {
  // Tab switching
  elements.tabBtns.forEach((btn) => {
    btn.addEventListener("click", () => {
      const tabId = btn.dataset.tab;
      switchTab(tabId);
    });
  });

  // Spam threshold slider
  elements.spamThreshold.addEventListener("input", (e) => {
    elements.spamThresholdValue.textContent = e.target.value + "%";
  });

  // Test connection
  elements.testConnectionBtn.addEventListener("click", testConnection);

  // Clear cache
  elements.clearCacheBtn.addEventListener("click", clearCache);

  // Reset settings
  elements.resetSettingsBtn.addEventListener("click", resetSettings);

  // Save
  elements.saveBtn.addEventListener("click", async () => {
    readUI();
    await saveSettings();
  });

  // Cancel
  elements.cancelBtn.addEventListener("click", () => {
    window.close();
  });
}

/**
 * Switch active tab
 */
function switchTab(tabId) {
  // Update buttons
  elements.tabBtns.forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.tab === tabId);
  });

  // Update content
  elements.tabContents.forEach((content) => {
    content.classList.toggle("active", content.id === `${tabId}-tab`);
  });
}

/**
 * Check backend health
 */
async function checkBackendHealth() {
  elements.statusDot.className = "status-dot";
  elements.statusText.textContent = "Checking...";

  try {
    const response = await messenger.runtime.sendMessage({
      action: "healthCheck",
    });

    if (response.health && response.health.status === "healthy") {
      elements.statusDot.className = "status-dot online";
      elements.statusText.textContent = `Connected (v${response.health.version})`;
    } else {
      elements.statusDot.className = "status-dot offline";
      elements.statusText.textContent = "Backend offline";
    }
  } catch (error) {
    console.error("Health check failed:", error);
    elements.statusDot.className = "status-dot offline";
    elements.statusText.textContent = "Backend offline";
  }
}

/**
 * Test connection to backend
 */
async function testConnection() {
  const url = elements.backendUrl.value.trim();

  elements.testConnectionBtn.textContent = "Testing...";
  elements.testConnectionBtn.disabled = true;
  elements.connectionResult.classList.add("hidden");

  try {
    const response = await fetch(`${url}/health`, {
      method: "GET",
      signal: AbortSignal.timeout(5000),
    });

    if (response.ok) {
      const data = await response.json();
      showConnectionResult(
        true,
        `✅ Connected successfully! Backend version: ${data.version}`
      );
    } else {
      showConnectionResult(
        false,
        `❌ Connection failed: HTTP ${response.status}`
      );
    }
  } catch (error) {
    showConnectionResult(false, `❌ Connection failed: ${error.message}`);
  } finally {
    elements.testConnectionBtn.textContent = "Test Connection";
    elements.testConnectionBtn.disabled = false;
  }
}

/**
 * Show connection test result
 */
function showConnectionResult(success, message) {
  elements.connectionResult.className = `connection-result ${
    success ? "success" : "error"
  }`;
  elements.connectionResult.textContent = message;
  elements.connectionResult.classList.remove("hidden");
}

/**
 * Clear cache
 */
async function clearCache() {
  if (
    !confirm(
      "This will clear all cached classification data. Continue?"
    )
  ) {
    return;
  }

  try {
    // Clear all analysis_ keys
    const allData = await messenger.storage.local.get(null);
    const keysToRemove = Object.keys(allData).filter((key) =>
      key.startsWith("analysis_")
    );

    if (keysToRemove.length > 0) {
      await messenger.storage.local.remove(keysToRemove);
      showNotification(`Cleared ${keysToRemove.length} cached items`);
    } else {
      showNotification("Cache is already empty");
    }
  } catch (error) {
    console.error("Failed to clear cache:", error);
    alert("Failed to clear cache: " + error.message);
  }
}

/**
 * Reset settings to defaults
 */
async function resetSettings() {
  if (
    !confirm(
      "This will reset all settings to default values. Continue?"
    )
  ) {
    return;
  }

  settings = { ...DEFAULT_SETTINGS };
  populateUI();
  await saveSettings();
  showNotification("Settings reset to defaults");
}

/**
 * Show save notification
 */
function showNotification(message) {
  const notification = elements.saveNotification;
  notification.querySelector(".notification-text").textContent = message;
  notification.classList.remove("hidden");

  setTimeout(() => {
    notification.classList.add("hidden");
  }, 3000);
}

// Initialize on load
init();
