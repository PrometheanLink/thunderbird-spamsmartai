/**
 * Panel UI Logic
 * Displays email classification results
 */

import { PRIORITY_LEVEL, PRIORITY_ICONS } from "../utils/constants.js";

// UI Elements
const elements = {
  loading: document.getElementById("loading"),
  error: document.getElementById("error"),
  errorText: document.getElementById("error-text"),
  retryBtn: document.getElementById("retry-btn"),
  results: document.getElementById("results"),
  noAnalysis: document.getElementById("no-analysis"),
  backendStatus: document.getElementById("backend-status"),
  statusDot: document.getElementById("status-dot"),
  statusText: document.getElementById("status-text"),
  // Results
  categoryBadge: document.getElementById("category-badge"),
  categoryName: document.getElementById("category-name"),
  categoryConfidence: document.getElementById("category-confidence"),
  spamIndicator: document.getElementById("spam-indicator"),
  spamText: document.getElementById("spam-text"),
  spamReason: document.getElementById("spam-reason"),
  priorityIndicator: document.getElementById("priority-indicator"),
  priorityIcon: document.getElementById("priority-icon"),
  priorityText: document.getElementById("priority-text"),
  priorityConfidence: document.getElementById("priority-confidence"),
  priorityFactors: document.getElementById("priority-factors"),
  // Diagnostics
  processingTime: document.getElementById("processing-time"),
  modelUsed: document.getElementById("model-used"),
  fallbackRules: document.getElementById("fallback-rules"),
  // Feedback
  correctCategory: document.getElementById("correct-category"),
  correctSpam: document.getElementById("correct-spam"),
  correctPriority: document.getElementById("correct-priority"),
  feedbackNotes: document.getElementById("feedback-notes"),
  submitFeedbackBtn: document.getElementById("submit-feedback-btn"),
  cancelFeedbackBtn: document.getElementById("cancel-feedback-btn"),
  feedbackStatus: document.getElementById("feedback-status"),
};

// Current message ID and analysis metadata
let currentMessageId = null;
let currentAnalysis = null; // Stores analysis_id, email_id for feedback

/**
 * Initialize panel
 */
async function init() {
  console.log("🚀 Panel initializing...");

  // Check backend health
  await checkBackendHealth();

  // Get current message
  const tabs = await messenger.mailTabs.query({ active: true, currentWindow: true });
  if (tabs.length === 0) {
    showState("error", "No active mail tab");
    return;
  }

  const message = await messenger.messageDisplay.getDisplayedMessage(tabs[0].id);
  if (!message) {
    showState("noAnalysis");
    return;
  }

  currentMessageId = message.id;
  console.log(`📧 Current message ID: ${currentMessageId}`);

  // Load analysis
  await loadAnalysis();
}

/**
 * Check backend health
 */
async function checkBackendHealth() {
  try {
    const response = await messenger.runtime.sendMessage({
      action: "healthCheck",
    });

    if (response.health && response.health.status === "healthy") {
      elements.statusDot.className = "status-dot online";
      elements.statusText.textContent = "Connected";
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
 * Load analysis for current message
 */
async function loadAnalysis() {
  showState("loading");

  try {
    const response = await messenger.runtime.sendMessage({
      action: "getAnalysis",
      messageId: currentMessageId,
    });

    if (response.analysis) {
      displayAnalysis(response.analysis);
    } else {
      showState("noAnalysis");
    }
  } catch (error) {
    console.error("Failed to load analysis:", error);
    showState("error", error.message);
  }
}

/**
 * Display analysis results
 */
function displayAnalysis(analysis) {
  console.log("📊 Displaying analysis:", analysis);

  // Check if analysis has error
  if (analysis.error) {
    showState("error", analysis.error);
    return;
  }

  // Store analysis metadata for feedback submission
  currentAnalysis = {
    analysis_id: analysis.analysis_id,
    email_id: analysis.email_id,
  };

  const { results, flags, diagnostics } = analysis;

  // Category
  if (results.category) {
    elements.categoryName.textContent = results.category.name;
    elements.categoryConfidence.textContent = `${(
      results.category.confidence * 100
    ).toFixed(0)}%`;
    elements.categoryBadge.style.borderColor = getCategoryColor(results.category.id);
    elements.categoryBadge.style.color = getCategoryColor(results.category.id);
  }

  // Spam
  if (results.spam) {
    const isSpam = results.spam.is_spam;
    elements.spamIndicator.className = `spam-indicator ${
      isSpam ? "is-spam" : "not-spam"
    }`;
    elements.spamText.textContent = isSpam ? "⚠️ Spam Detected" : "✓ Not Spam";
    elements.spamReason.textContent = results.spam.reason;
  }

  // Priority
  if (results.priority) {
    const level = results.priority.level;
    elements.priorityIcon.textContent = PRIORITY_ICONS[level] || "⭐";
    elements.priorityText.textContent = level;
    elements.priorityText.className = `priority-text ${level}`;
    elements.priorityConfidence.textContent = `${(
      results.priority.score * 100
    ).toFixed(0)}%`;
    elements.priorityFactors.textContent = results.priority.factors.join(", ");
  }

  // Diagnostics
  if (diagnostics) {
    elements.processingTime.textContent = `${diagnostics.processing_ms}ms`;
    elements.modelUsed.textContent = diagnostics.model_used || "N/A";
    elements.fallbackRules.textContent = flags.used_fallback_rules ? "Yes" : "No";
  }

  showState("results");
}

/**
 * Show specific state
 */
function showState(state, message = null) {
  // Hide all sections
  elements.loading.classList.add("hidden");
  elements.error.classList.add("hidden");
  elements.results.classList.add("hidden");
  elements.noAnalysis.classList.add("hidden");

  // Show requested section
  switch (state) {
    case "loading":
      elements.loading.classList.remove("hidden");
      break;
    case "error":
      elements.error.classList.remove("hidden");
      if (message) {
        elements.errorText.textContent = message;
      }
      break;
    case "results":
      elements.results.classList.remove("hidden");
      break;
    case "noAnalysis":
      elements.noAnalysis.classList.remove("hidden");
      break;
  }
}

/**
 * Get category color (stub for Phase 1)
 */
function getCategoryColor(categoryId) {
  const colors = {
    cat_personal: "#4CAF50",
    cat_work: "#2196F3",
    cat_finance: "#FF9800",
    cat_newsletters: "#9C27B0",
    cat_social: "#E91E63",
    cat_promotions: "#FF5722",
    cat_updates: "#00BCD4",
  };
  return colors[categoryId] || "#667eea";
}

/**
 * Submit feedback to backend
 */
async function submitFeedback() {
  if (!currentAnalysis) {
    showFeedbackStatus("error", "No analysis data available");
    return;
  }

  // Collect corrections (only include fields that were changed)
  const corrections = {};

  if (elements.correctCategory.value) {
    corrections.category_id = elements.correctCategory.value;
  }

  if (elements.correctSpam.value) {
    corrections.is_spam = elements.correctSpam.value === "true";
  }

  if (elements.correctPriority.value) {
    corrections.priority_level = elements.correctPriority.value;
  }

  // Check if any corrections were made
  if (Object.keys(corrections).length === 0 && !elements.feedbackNotes.value.trim()) {
    showFeedbackStatus("error", "Please select at least one correction or add notes");
    return;
  }

  // Build feedback request
  const feedbackData = {
    email_id: currentAnalysis.email_id,
    analysis_id: currentAnalysis.analysis_id,
    corrections: corrections,
  };

  // Add notes if provided
  if (elements.feedbackNotes.value.trim()) {
    feedbackData.notes = elements.feedbackNotes.value.trim();
  }

  console.log("📝 Submitting feedback:", feedbackData);

  // Disable submit button
  elements.submitFeedbackBtn.disabled = true;
  elements.submitFeedbackBtn.textContent = "Submitting...";
  showFeedbackStatus("info", "Submitting feedback...");

  try {
    const response = await messenger.runtime.sendMessage({
      action: "submitFeedback",
      feedbackData: feedbackData,
    });

    if (response.success) {
      console.log("✅ Feedback submitted successfully:", response.feedback);
      showFeedbackStatus("success", "✓ Feedback submitted! System is learning...");

      // Clear form after short delay
      setTimeout(() => {
        clearFeedbackForm();
      }, 2000);
    } else {
      console.error("❌ Feedback submission failed:", response.error);
      showFeedbackStatus("error", response.error || "Failed to submit feedback");
    }
  } catch (error) {
    console.error("❌ Feedback submission error:", error);
    showFeedbackStatus("error", error.message || "Failed to submit feedback");
  } finally {
    // Re-enable submit button
    elements.submitFeedbackBtn.disabled = false;
    elements.submitFeedbackBtn.textContent = "Submit Feedback";
  }
}

/**
 * Clear feedback form
 */
function clearFeedbackForm() {
  elements.correctCategory.value = "";
  elements.correctSpam.value = "";
  elements.correctPriority.value = "";
  elements.feedbackNotes.value = "";
  elements.feedbackStatus.classList.add("hidden");
}

/**
 * Show feedback status message
 */
function showFeedbackStatus(type, message) {
  elements.feedbackStatus.textContent = message;
  elements.feedbackStatus.className = `feedback-status ${type}`;
  elements.feedbackStatus.classList.remove("hidden");
}

// Event Listeners
elements.retryBtn.addEventListener("click", loadAnalysis);
elements.submitFeedbackBtn.addEventListener("click", submitFeedback);
elements.cancelFeedbackBtn.addEventListener("click", clearFeedbackForm);

// Initialize on load
init();
