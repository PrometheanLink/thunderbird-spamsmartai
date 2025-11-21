/**
 * Backend API Client
 * Handles all communication with the FastAPI backend
 */

import { API_CONFIG, CLIENT_VERSION, ERROR_CODE } from "../utils/constants.js";

class BackendClient {
  constructor() {
    this.baseUrl = API_CONFIG.BASE_URL;
    this.apiVersion = API_CONFIG.VERSION;
    this.timeout = API_CONFIG.TIMEOUT;
  }

  /**
   * Make HTTP request with timeout
   */
  async _request(method, path, data = null) {
    const url = `${this.baseUrl}${path}`;

    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), this.timeout);

    try {
      const options = {
        method,
        headers: {
          "Content-Type": "application/json",
        },
        signal: controller.signal,
      };

      if (data) {
        options.body = JSON.stringify(data);
      }

      const response = await fetch(url, options);
      clearTimeout(timeoutId);

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(
          errorData.message || `HTTP ${response.status}: ${response.statusText}`
        );
      }

      return await response.json();
    } catch (error) {
      clearTimeout(timeoutId);

      if (error.name === "AbortError") {
        throw new Error("Request timeout");
      }

      throw error;
    }
  }

  /**
   * Check backend health
   */
  async healthCheck() {
    try {
      return await this._request("GET", "/health");
    } catch (error) {
      console.error("Health check failed:", error);
      return {
        status: "error",
        error: error.message,
        backend_available: false,
      };
    }
  }

  /**
   * Get system configuration
   */
  async getConfig() {
    return await this._request("GET", `/api/${this.apiVersion}/config`);
  }

  /**
   * Analyze an email
   * @param {Object} emailData - Email data object
   * @returns {Promise<Object>} Analysis result
   */
  async analyzeEmail(emailData) {
    const requestData = {
      client_version: CLIENT_VERSION,
      email: {
        client_email_id: emailData.id,
        account_id: emailData.accountId,
        folder: emailData.folder,
        from: emailData.from,
        to: emailData.to || [],
        cc: emailData.cc || [],
        bcc: emailData.bcc || [],
        subject: emailData.subject || "",
        body_plain: emailData.bodyPlain || "",
        body_html: emailData.bodyHtml || "",
        timestamp: emailData.timestamp,
        headers: emailData.headers || {},
        thread_id_hint: emailData.threadId || null,
      },
      requested_outputs: {
        categorization: true,
        spam_score: true,
        priority: true,
        actions: false, // Phase 3
        auto_reply_suggestion: false, // Phase 3
      },
    };

    try {
      return await this._request(
        "POST",
        `/api/${this.apiVersion}/email/analyze`,
        requestData
      );
    } catch (error) {
      console.error("Email analysis failed:", error);
      throw error;
    }
  }

  /**
   * Submit user feedback
   * @param {Object} feedbackData - Feedback data with structure:
   *   {
   *     email_id: string,
   *     analysis_id: string,
   *     corrections: {
   *       category_id?: string,
   *       is_spam?: boolean,
   *       priority_level?: string
   *     },
   *     notes?: string,
   *     user_id?: string
   *   }
   * @returns {Promise<Object>} Feedback submission result
   */
  async submitFeedback(feedbackData) {
    return await this._request(
      "POST",
      `/api/${this.apiVersion}/feedback`,
      feedbackData
    );
  }
}

// Export singleton instance
export const backendClient = new BackendClient();
