"""
Ollama Client
Handles communication with local Ollama LLM for email classification
"""

import json
import re
import asyncio
from typing import Dict, Any, Optional
import aiohttp
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)


class OllamaClient:
    """
    Wrapper for Ollama API with robust error handling and fallback support

    Lessons from Gravco:
    - Defensive JSON parsing with regex extraction
    - Graceful degradation when LLM fails
    - Proper timeout handling
    - Clear error logging
    """

    def __init__(
        self,
        host: str = None,
        model: str = None,
        timeout: int = 30
    ):
        self.host = host or settings.ollama_host
        self.model = model or settings.ollama_model
        self.timeout = timeout
        self.session: Optional[aiohttp.ClientSession] = None

    async def _get_session(self) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=self.timeout)
            )
        return self.session

    async def close(self):
        """Close the aiohttp session"""
        if self.session and not self.session.closed:
            await self.session.close()

    async def health_check(self) -> bool:
        """
        Check if Ollama is reachable and responding
        Returns: True if healthy, False otherwise
        """
        try:
            session = await self._get_session()
            async with session.get(f"{self.host}/api/tags") as response:
                if response.status == 200:
                    data = await response.json()
                    # Check if our model is available
                    models = [m.get("name", "") for m in data.get("models", [])]
                    has_model = any(self.model in m for m in models)

                    if not has_model:
                        logger.warning(f"Ollama is running but model '{self.model}' not found. Available: {models}")

                    return True
                return False
        except Exception as e:
            logger.warning(f"Ollama health check failed: {e}")
            return False

    async def classify_email(self, email_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Classify email using Ollama LLM

        Args:
            email_data: Dictionary with email fields (from, subject, body_plain, etc.)

        Returns:
            Dictionary with classification results or None if failed:
            {
                "category": "finance" | "work" | "personal" | etc,
                "category_confidence": 0.0-1.0,
                "spam_score": 0.0-1.0,
                "spam_reason": "explanation",
                "priority_level": "high" | "medium" | "low",
                "priority_score": 0.0-1.0,
                "priority_factors": ["factor1", "factor2"],
                "reasoning": "explanation of classification"
            }
        """
        try:
            prompt = self._build_classification_prompt(email_data)

            session = await self._get_session()

            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "format": "json"  # Request JSON response
            }

            logger.debug(f"Sending classification request to Ollama for email from {email_data.get('from', 'unknown')}")

            async with session.post(f"{self.host}/api/generate", json=payload) as response:
                if response.status != 200:
                    text = await response.text()
                    logger.error(f"Ollama API error {response.status}: {text}")
                    return None

                result = await response.json()
                llm_response = result.get("response", "")

                # Defensive JSON extraction (Gravco pattern)
                classification = self._parse_classification_response(llm_response)

                if classification:
                    logger.info(f"Email classified: category={classification.get('category')}, spam={classification.get('spam_score'):.2f}, priority={classification.get('priority_level')}")
                    return classification
                else:
                    logger.warning(f"Failed to parse Ollama response: {llm_response[:200]}")
                    return None

        except asyncio.TimeoutError:
            logger.error(f"Ollama request timed out after {self.timeout}s")
            return None
        except Exception as e:
            logger.error(f"Ollama classification failed: {e}")
            return None

    def _build_classification_prompt(self, email_data: Dict[str, Any]) -> str:
        """
        Build the prompt for email classification
        """
        from_addr = email_data.get("from", "unknown")
        subject = email_data.get("subject", "(no subject)")
        body = email_data.get("body_plain", "")[:1000]  # Limit body length

        prompt = f"""You are an email classification assistant. Analyze this email and provide a JSON response.

Email Details:
From: {from_addr}
Subject: {subject}
Body Preview: {body}

Classify this email and respond ONLY with valid JSON in this exact format:
{{
  "category": "one of: personal, work, finance, newsletters, social, promotions, updates",
  "category_confidence": 0.85,
  "spam_score": 0.1,
  "spam_reason": "brief explanation if spam > 0.7",
  "priority_level": "high or medium or low",
  "priority_score": 0.7,
  "priority_factors": ["factor 1", "factor 2"],
  "reasoning": "brief explanation of classification"
}}

Consider:
- Spam indicators: suspicious links, excessive caps, urgency tactics, unknown sender
- Priority: deadlines, important senders, action items, keywords like "urgent"
- Category: content topic, sender domain, typical patterns

Respond with ONLY the JSON object, no other text."""

        return prompt

    def _parse_classification_response(self, response: str) -> Optional[Dict[str, Any]]:
        """
        Parse LLM response with defensive extraction

        Uses regex to find JSON even if LLM adds extra text
        (Gravco pattern: never trust LLM output format)
        """
        try:
            # Try direct JSON parse first
            return json.loads(response)
        except json.JSONDecodeError:
            # Extract JSON using regex (defensive)
            json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
            match = re.search(json_pattern, response, re.DOTALL)

            if match:
                try:
                    return json.loads(match.group(0))
                except json.JSONDecodeError:
                    pass

        # If all parsing fails, return None
        return None

    async def __aenter__(self):
        """Context manager entry"""
        await self._get_session()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        await self.close()
