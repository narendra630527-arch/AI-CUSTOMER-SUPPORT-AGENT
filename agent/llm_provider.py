"""
Configurable LLM Client supporting Anthropic Claude, OpenAI, Gemini, or Grounded Fallback.
"""
import os
import requests
from typing import Dict, Any, Optional

class LLMProvider:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "fallback").lower()
        self.api_key = os.getenv("LLM_API_KEY", os.getenv("ANTHROPIC_API_KEY", os.getenv("OPENAI_API_KEY", "")))
        self.model_name = os.getenv("LLM_MODEL", "claude-3-5-sonnet-20241022" if self.provider == "claude" else "gpt-4o")

    def generate_response(self, system_prompt: str, user_prompt: str, context_text: str = "", source_type: str = "GENERAL_LLM") -> str:
        """
        Generates text response from configured LLM provider, falling back seamlessly if unavailable.
        """
        if self.provider == "claude" and self.api_key:
            res = self._call_claude(system_prompt, user_prompt)
            if res:
                return res
        elif self.provider == "openai" and self.api_key:
            res = self._call_openai(system_prompt, user_prompt)
            if res:
                return res
        elif self.provider == "gemini" and self.api_key:
            res = self._call_gemini(system_prompt, user_prompt)
            if res:
                return res

        # Grounded Fallback Response Synthesizer
        return self._fallback_synthesis(user_prompt, source_type, context_text)

    def _call_claude(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        try:
            url = "https://api.anthropic.com/v1/messages"
            headers = {
                "x-api-key": self.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "max_tokens": 512,
                "system": system_prompt,
                "messages": [{"role": "user", "content": user_prompt}]
            }
            resp = requests.post(url, json=payload, headers=headers, timeout=10)
            if resp.status_code == 200:
                return resp.json()["content"][0]["text"]
        except Exception as e:
            print(f"Claude API Call Error: {e}")
        return None

    def _call_openai(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        try:
            url = "https://api.openai.com/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            payload = {
                "model": self.model_name,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ]
            }
            resp = requests.post(url, json=payload, headers=headers, timeout=10)
            if resp.status_code == 200:
                return resp.json()["choices"][0]["message"]["content"]
        except Exception as e:
            print(f"OpenAI API Call Error: {e}")
        return None

    def _call_gemini(self, system_prompt: str, user_prompt: str) -> Optional[str]:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={self.api_key}"
            payload = {
                "contents": [{
                    "parts": [{"text": f"{system_prompt}\n\n{user_prompt}"}]
                }]
            }
            resp = requests.post(url, json=payload, timeout=10)
            if resp.status_code == 200:
                return resp.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print(f"Gemini API Call Error: {e}")
        return None

    def _fallback_synthesis(self, user_prompt: str, source_type: str, context_text: str) -> str:
        """
        Synthesizes a clean, grounded answer when external LLM API keys are not provided.
        """
        if source_type == "RAG" and context_text:
            return f"Based on NovaCart company policy:\n\n{context_text}\n\nIf you have further questions or need additional details, please let me know!"
        
        if source_type == "LIVE_API" and context_text:
            return f"Here is the latest live status from our backend system:\n\n{context_text}\n\nPlease let me know if you would like me to assist with anything else regarding this order."

        return "I am NovaCart's AI Customer Support Agent. How can I assist you today with product inquiries, order tracking, or company policies?"
