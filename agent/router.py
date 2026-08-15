"""
Enhanced Query Routing Engine with comprehensive intent classification:
1. GREETING / CONVERSATIONAL
2. GIBBERISH / INVALID INPUT
3. UNCLEAR / AMBIGUOUS INTENT
4. OUT OF SCOPE
5. SHORT QUERY / CLARIFICATION
6. PRIORITY 1: RAG Policy Docs
7. PRIORITY 2: Live Backend APIs (Order/Account/Refund)
8. PRIORITY 3: General Knowledge Base LLM
"""
import re
from typing import Dict, Any, Tuple

from ingestion.vector_store import VectorStoreManager
from agent.rag_engine import RAGEngine
from agent.mock_backend_api import MockBackendAPI
from agent.llm_provider import LLMProvider
from agent.memory import SessionMemoryManager
from agent.logger import QueryLogger
from agent.prompts import SYSTEM_PROMPT, build_user_prompt

class AgentRouter:
    # Out of scope domain topics
    OUT_OF_SCOPE_KEYWORDS = {
        "weather", "president", "joke", "poem", "movie", "cricket", "match", "bitcoin",
        "college", "assignment", "python", "artificial intelligence", "restaurant",
        "capital of france", "who won", "teach me"
    }

    # Greetings & Gratitude phrases
    GREETINGS = {
        "hi", "hello", "hey", "good morning", "good evening", "how are you", "how are you?",
        "thanks", "thank you", "that's helpful", "great thanks", "perfect", "goodbye",
        "bye", "what can you do", "can you help me"
    }

    # Unclear / ambiguous statements
    UNCLEAR_PATTERNS = [
        r"^i have a problem\.?$",
        r"^something is wrong\.?$",
        r"^my order issue\.?$",
        r"^payment problem\.?$",
        r"^account problem\.?$",
        r"^it's not working\.?$",
        r"^what happened\??$",
        r"^i need help with this\.?$",
        r"^can you fix it\??$",
        r"^why isn't it working\??$",
        r"^i have an issue with my order\.?$",
        r"^there is a problem with my account\.?$",
        r"^help me with this\.?$",
        r"^problem\??$"
    ]

    # Short query triggers mapping to summary topics
    SHORT_QUERY_MAP = {
        "refund": "Are you asking about our refund policy timeframe, checking the status of an existing refund, or disputing a charge?",
        "shipping": "We offer Standard (3-5 days), Express (1-2 days), and Overnight delivery. Would you like shipping rates or delivery tracking?",
        "return": "NovaCart offers a 14-day return policy for eligible unused items. Would you like steps on how to initiate a return?",
        "payment": "We accept Credit/Debit cards, PayPal, and Apple Pay. Are you looking to update a payment method or reporting a failed transaction?",
        "password": "You can reset your password anytime via the 'Forgot Password' link on the login page. Did you need help with a reset email?",
        "account": "I can help with account login, password resets, email updates, or 2FA settings. What account detail do you need help with?",
        "delivery": "Standard delivery takes 3-5 business days. Do you have an Order ID to check your live delivery status?",
        "tracking": "To track your package, please provide your Order ID (e.g. #ORD-99231).",
        "exchange": "Exchanges are supported within 14 days for different sizes or colors. Would you like to start an exchange?",
        "billing": "You can view your itemized billing history in Account > Billing. Do you have a question about a specific charge?",
        "429": "Error 429 indicates too many rapid requests. Please wait 5 minutes and clear browser cookies before trying again.",
        "help": "I can assist with billing, account access, shipping tracking, returns, and security. What issue can I help resolve?",
        "cancel": "Orders in 'Processing' status can be cancelled immediately for a full refund. Do you have an Order ID to cancel?",
        "invoice": "Invoices can be downloaded under Account > Billing History. Would you like instructions to view past statements?",
        "security": "If you suspect unauthorized account access, we recommend resetting your password immediately and enabling 2FA.",
        "subscription": "Subscriptions auto-renew monthly. You can manage or cancel auto-renewal in Account Settings > Subscriptions."
    }

    def __init__(self, vector_db_dir: str = "./ingestion/chroma_db", similarity_threshold: float = 0.35):
        self.vector_store = VectorStoreManager(db_dir=vector_db_dir)
        self.rag_engine = RAGEngine(self.vector_store, similarity_threshold=similarity_threshold)
        self.llm_provider = LLMProvider()
        self.memory = SessionMemoryManager(max_turns=5)
        self.logger = QueryLogger()

    def process_query(self, query: str, session_id: str = "default_session") -> Dict[str, Any]:
        query_clean = query.strip()
        q_lower = query_clean.lower()
        history_text = self.memory.get_formatted_history(session_id)

        # Check Human Escalation Triggers first
        escalate, escalation_reason = self._evaluate_escalation_triggers(query_clean)

        # -------------------------------------------------------------
        # CATEGORY A: Gibberish / Invalid Keyboard Mash
        # -------------------------------------------------------------
        if self._is_gibberish(query_clean):
            response = "I couldn't understand that message. Please rephrase your question in a few words."
            return self._format_and_log(session_id, query_clean, response, "INVALID_INPUT", 1.0, escalate, escalation_reason)

        # -------------------------------------------------------------
        # CATEGORY B: Greetings & Gratitude
        # -------------------------------------------------------------
        if q_lower in self.GREETINGS or q_lower.replace("!", "").replace(".", "") in self.GREETINGS:
            if "thank" in q_lower or "great" in q_lower or "perfect" in q_lower:
                response = "You're very welcome! Let me know if you need anything else."
            elif "bye" in q_lower:
                response = "Goodbye! Have a great day with NovaCart."
            else:
                response = "Hello! Welcome to NovaCart Support. How can I assist you today with orders, billing, accounts, or returns?"
            return self._format_and_log(session_id, query_clean, response, "GREETING", 1.0, escalate, escalation_reason)

        # -------------------------------------------------------------
        # CATEGORY C: Out-of-Scope Questions
        # -------------------------------------------------------------
        if any(topic in q_lower for topic in self.OUT_OF_SCOPE_KEYWORDS):
            response = "Sorry, that request isn't covered by my support knowledge base. I can help with billing, accounts, shipping, returns, technical support, and security-related questions."
            return self._format_and_log(session_id, query_clean, response, "OUT_OF_SCOPE", 1.0, escalate, escalation_reason)

        # -------------------------------------------------------------
        # CATEGORY D: Unclear / Ambiguous Intent
        # -------------------------------------------------------------
        if self._is_unclear(query_clean) and not history_text:
            response = "I'd be happy to help. Could you tell me a little more about the problem—for example, is it related to your account, payment, order, or delivery?"
            return self._format_and_log(session_id, query_clean, response, "UNCLEAR_INTENT", 1.0, escalate, escalation_reason)

        # -------------------------------------------------------------
        # CATEGORY E: Single-Word Short Questions
        # -------------------------------------------------------------
        short_word = q_lower.replace("?", "").replace("!", "").strip()
        if short_word in self.SHORT_QUERY_MAP and not history_text:
            response = self.SHORT_QUERY_MAP[short_word]
            return self._format_and_log(session_id, query_clean, response, "SHORT_QUERY", 0.90, escalate, escalation_reason)

        # -------------------------------------------------------------
        # PRIORITY 1: Check Company Policy Docs via RAG Retrieval
        # -------------------------------------------------------------
        # Combine conversation history with query for follow-up context resolution
        effective_query = f"{history_text}\nCurrent Question: {query_clean}" if history_text else query_clean
        
        is_live_order_intent = bool(
            MockBackendAPI.extract_order_id(query_clean) or 
            any(w in q_lower for w in ["where is my order", "order status", "track order", "where's my package"])
        )

        is_rag_match, top_score, rag_context, rag_matches = self.rag_engine.search_policy(effective_query)

        if is_rag_match and not is_live_order_intent:
            user_prompt = build_user_prompt(query_clean, source_type="RAG", context_text=rag_context, chat_history=history_text)
            response = self.llm_provider.generate_response(SYSTEM_PROMPT, user_prompt, context_text=rag_context, source_type="RAG")
            return self._format_and_log(session_id, query_clean, response, "RAG", top_score, escalate, escalation_reason, context_used=rag_context)

        # -------------------------------------------------------------
        # PRIORITY 2: Check Live Data Backend APIs
        # -------------------------------------------------------------
        order_id = MockBackendAPI.extract_order_id(query_clean)
        cust_id = MockBackendAPI.extract_customer_id(query_clean)

        if order_id or cust_id or is_live_order_intent or "refund" in q_lower:
            if "refund" in q_lower and order_id:
                api_result = MockBackendAPI.check_refund_eligibility(order_id)
            elif cust_id:
                api_result = MockBackendAPI.get_account_info(cust_id)
            else:
                target_order = order_id or "ORD-99231"
                api_result = MockBackendAPI.get_order_status(target_order)

            api_context = api_result["formatted_text"]
            user_prompt = build_user_prompt(query_clean, source_type="LIVE_API", context_text=api_context, chat_history=history_text)
            response = self.llm_provider.generate_response(SYSTEM_PROMPT, user_prompt, context_text=api_context, source_type="LIVE_API")
            return self._format_and_log(session_id, query_clean, response, "LIVE_API", 0.95, escalate, escalation_reason, context_used=api_context)

        # -------------------------------------------------------------
        # PRIORITY 3: General Knowledge Base LLM Fallback
        # -------------------------------------------------------------
        user_prompt = build_user_prompt(query_clean, source_type="GENERAL_LLM", chat_history=history_text)
        response = self.llm_provider.generate_response(SYSTEM_PROMPT, user_prompt, source_type="GENERAL_LLM")
        return self._format_and_log(session_id, query_clean, response, "GENERAL_LLM", 0.70, escalate, escalation_reason, context_used="General Knowledge Base")

    def _format_and_log(self, session_id: str, query: str, response: str, source_used: str, confidence: float, escalate: bool, reason: str, context_used: str = "") -> Dict[str, Any]:
        self.memory.add_turn(session_id, query, response)
        self.logger.log_query(
            session_id=session_id,
            query=query,
            source_used=source_used,
            confidence_score=confidence,
            response=response,
            escalate=escalate,
            escalation_reason=reason
        )
        return {
            "session_id": session_id,
            "query": query,
            "response": response,
            "source_used": source_used,
            "confidence_score": confidence,
            "escalate": escalate,
            "escalation_reason": reason,
            "context_used": context_used
        }

    def _is_gibberish(self, text: str) -> bool:
        """
        Detects invalid keyboard mashes, non-word characters, or low vowel ratios.
        """
        clean = text.strip()
        if len(clean) < 2:
            return True

        # Pure special characters
        if re.match(r"^[@#\$%\^&\*\!\?\.\,\;\:\-\_\=\+\<\>\{\}\[\]\/\\|]+$", clean):
            return True

        # Repeating keyboard patterns
        mashes = ["asdfghjkl", "qwertyuiop", "xyzxyzxyz", "jshdksjdh", "qweqweqwe", "asdf 1234", "123456789asdf"]
        clean_lower = clean.lower()
        if any(m in clean_lower for m in mashes):
            return True

        # Word vowel ratio check for non-numeric words
        letters = [c for c in clean_lower if c.isalpha()]
        if len(letters) >= 5:
            vowels = [c for c in letters if c in "aeiou"]
            vowel_ratio = len(vowels) / len(letters)
            if vowel_ratio < 0.15: # unusually low vowel count
                return True

        return False

    def _is_unclear(self, text: str) -> bool:
        q_lower = text.lower().strip()
        for pat in self.UNCLEAR_PATTERNS:
            if re.search(pat, q_lower):
                return True
        return False

    def _evaluate_escalation_triggers(self, query: str) -> Tuple[bool, str]:
        q_lower = query.lower()

        # Rule A: Explicit Human Request
        if any(phrase in q_lower for phrase in [
            "human", "person", "representative", "real agent", "talk to manager",
            "speak to someone", "speak to an agent", "real person", "connect me with customer support",
            "don't want to talk to a bot", "nobody has responded", "this is ridiculous"
        ]):
            return True, "Customer requested human representative."

        # Rule B: Legal or Financial Threats / Chargebacks
        if any(phrase in q_lower for phrase in ["lawyer", "attorney", "lawsuit", "sue", "police", "fraud", "unauthorized charge", "chargeback"]):
            return True, "Legal dispute or fraud escalation triggered."

        # Rule C: Extreme Anger / Formal Complaints / Compromised Account
        if any(phrase in q_lower for phrase in [
            "terrible service", "scam", "report you", "file complaint", "worst company",
            "account may be compromised", "someone hacked my account", "unrecognized transaction"
        ]):
            return True, "Security compromise or severe complaint escalation triggered."

        return False, ""
