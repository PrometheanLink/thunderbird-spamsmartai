/**
 * Background Script
 * Handles email interception and analysis
 */

// Import API client (using dynamic import for compatibility)
let backendClient;

// Initialize
(async () => {
  const module = await import("../api/backend_client.js");
  backendClient = module.backendClient;

  console.log("✅ SpamSmartAI background script loaded");

  // Check if this is first install
  await checkFirstInstall();

  // Check backend health on startup
  checkBackendHealth();
})();

/**
 * Check if this is first install and show welcome page
 */
async function checkFirstInstall() {
  try {
    const { welcomeShown } = await messenger.storage.local.get("welcomeShown");
    if (!welcomeShown) {
      // Open welcome page on first install
      messenger.tabs.create({
        url: messenger.runtime.getURL("src/ui/welcome.html"),
      });
    }
  } catch (error) {
    console.error("Failed to check first install:", error);
  }
}

/**
 * Check if backend is available
 */
async function checkBackendHealth() {
  try {
    const health = await backendClient.healthCheck();
    if (health.status === "healthy") {
      console.log("✅ Backend is healthy:", health);
    } else {
      console.warn("⚠️ Backend health check failed:", health);
    }
  } catch (error) {
    console.error("❌ Backend not available:", error.message);
  }
}

/**
 * Listen for new messages
 */
messenger.messages.onNewMailReceived.addListener(async (folder, messages) => {
  console.log(`📧 New mail received: ${messages.messages.length} message(s)`);

  for (const message of messages.messages) {
    try {
      await analyzeMessage(message);
    } catch (error) {
      console.error(`Failed to analyze message ${message.id}:`, error);
    }
  }
});

/**
 * Analyze a message
 * @param {Object} message - Thunderbird message object
 */
async function analyzeMessage(message) {
  console.log(`🔍 Analyzing message: ${message.subject}`);

  try {
    // Get full message details
    const fullMessage = await messenger.messages.getFull(message.id);

    // Get message body
    const bodyPlain = extractPlainTextBody(fullMessage);

    // Prepare email data for backend
    const emailData = {
      id: `tb-msg-${message.id}`,
      accountId: message.folder.accountId,
      folder: message.folder.path,
      from: message.author,
      to: message.recipients || [],
      cc: message.ccList || [],
      bcc: message.bccList || [],
      subject: message.subject,
      bodyPlain: bodyPlain,
      bodyHtml: null, // TODO: Extract HTML body if needed
      timestamp: new Date(message.date).toISOString(),
      headers: extractHeaders(fullMessage),
      threadId: message.messageId,
    };

    // Send to backend for analysis
    const analysis = await backendClient.analyzeEmail(emailData);

    console.log(`✅ Analysis complete for: ${message.subject}`, analysis);

    // Store analysis result
    await storeAnalysis(message.id, analysis);

    // Apply classification (Phase 1: just log, Phase 2: apply tags/badges)
    await applyClassification(message, analysis);
  } catch (error) {
    console.error(`Analysis failed for message ${message.id}:`, error);

    // Store error state
    await storeAnalysis(message.id, {
      error: error.message,
      timestamp: new Date().toISOString(),
    });
  }
}

/**
 * Extract plain text body from full message
 */
function extractPlainTextBody(fullMessage) {
  // Try to find plain text part
  if (fullMessage.parts) {
    for (const part of fullMessage.parts) {
      if (part.contentType === "text/plain" && part.body) {
        return part.body;
      }
      // Recursively check nested parts
      if (part.parts) {
        const nested = extractPlainTextFromParts(part.parts);
        if (nested) return nested;
      }
    }
  }

  return "";
}

/**
 * Recursively extract plain text from message parts
 */
function extractPlainTextFromParts(parts) {
  for (const part of parts) {
    if (part.contentType === "text/plain" && part.body) {
      return part.body;
    }
    if (part.parts) {
      const nested = extractPlainTextFromParts(part.parts);
      if (nested) return nested;
    }
  }
  return null;
}

/**
 * Extract relevant headers
 */
function extractHeaders(fullMessage) {
  const headers = {};

  if (fullMessage.headers) {
    // Common headers to extract
    const headerKeys = [
      "message-id",
      "in-reply-to",
      "references",
      "list-id",
      "list-unsubscribe",
    ];

    for (const key of headerKeys) {
      if (fullMessage.headers[key]) {
        headers[key] = fullMessage.headers[key];
      }
    }
  }

  return headers;
}

/**
 * Store analysis result in local storage
 */
async function storeAnalysis(messageId, analysis) {
  const key = `analysis_${messageId}`;
  await messenger.storage.local.set({ [key]: analysis });
}

/**
 * Retrieve analysis result from local storage
 */
async function getAnalysis(messageId) {
  const key = `analysis_${messageId}`;
  const result = await messenger.storage.local.get(key);
  return result[key] || null;
}

/**
 * Apply classification to message (Phase 1: just log)
 */
async function applyClassification(message, analysis) {
  const { results } = analysis;

  // Phase 1: Just log the classification
  console.log("📊 Classification:", {
    messageId: message.id,
    subject: message.subject,
    category: results.category?.name,
    spam: results.spam?.is_spam,
    priority: results.priority?.level,
  });

  // Phase 2: Apply tags, badges, etc.
  // TODO: Use Thunderbird API to:
  // - Add tags for categories
  // - Set priority flags
  // - Move spam to Junk folder
}

/**
 * Message listener for popup communication
 */
messenger.runtime.onMessage.addListener((request, sender, sendResponse) => {
  (async () => {
    switch (request.action) {
      case "getAnalysis":
        const analysis = await getAnalysis(request.messageId);
        sendResponse({ analysis });
        break;

      case "healthCheck":
        const health = await backendClient.healthCheck();
        sendResponse({ health });
        break;

      case "submitFeedback":
        try {
          console.log("📝 Submitting feedback to backend:", request.feedbackData);
          const feedbackResponse = await backendClient.submitFeedback(request.feedbackData);
          console.log("✅ Feedback submitted:", feedbackResponse);
          sendResponse({ success: true, feedback: feedbackResponse });
        } catch (error) {
          console.error("❌ Feedback submission failed:", error);
          sendResponse({ success: false, error: error.message });
        }
        break;

      default:
        sendResponse({ error: "Unknown action" });
    }
  })();

  return true; // Indicates async response
});

console.log("✅ SpamSmartAI background script initialized");
