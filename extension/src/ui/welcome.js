/**
 * Welcome Page Logic
 */

// Elements
const elements = {
  testConnectionBtn: document.getElementById("test-connection-btn"),
  connectionStatus: document.getElementById("connection-status"),
  openSettingsBtn: document.getElementById("open-settings-btn"),
  dontShowAgain: document.getElementById("dont-show-again"),
  closeBtn: document.getElementById("close-btn"),
};

// Test connection
elements.testConnectionBtn.addEventListener("click", async () => {
  elements.testConnectionBtn.textContent = "Testing...";
  elements.testConnectionBtn.disabled = true;

  try {
    const response = await messenger.runtime.sendMessage({
      action: "healthCheck",
    });

    if (response.health && response.health.status === "healthy") {
      showConnectionStatus(
        true,
        `✅ Connected! Backend v${response.health.version} is running.`
      );
    } else {
      showConnectionStatus(false, "❌ Backend is offline or unreachable.");
    }
  } catch (error) {
    showConnectionStatus(false, `❌ Connection failed: ${error.message}`);
  } finally {
    elements.testConnectionBtn.textContent = "Test Backend Connection";
    elements.testConnectionBtn.disabled = false;
  }
});

// Show connection status
function showConnectionStatus(success, message) {
  elements.connectionStatus.className = `connection-status ${
    success ? "success" : "error"
  }`;
  elements.connectionStatus.textContent = message;
  elements.connectionStatus.classList.remove("hidden");
}

// Open settings
elements.openSettingsBtn.addEventListener("click", () => {
  messenger.runtime.openOptionsPage();
});

// Close welcome page
elements.closeBtn.addEventListener("click", async () => {
  // Save "don't show again" preference if checked
  if (elements.dontShowAgain.checked) {
    await messenger.storage.local.set({ welcomeShown: true });
  }

  window.close();
});

// Handle doc links (placeholder for now)
document.querySelectorAll(".doc-link").forEach((link) => {
  link.addEventListener("click", (e) => {
    e.preventDefault();
    const doc = e.currentTarget.dataset.doc;
    alert(`Documentation for "${doc}" coming soon!`);
  });
});

console.log("Welcome page loaded");
