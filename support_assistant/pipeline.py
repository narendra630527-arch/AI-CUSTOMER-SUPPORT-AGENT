"""
End-to-End Pipeline Orchestrator for NovaCart AI Support Assistant (Phase 3).
Supports sync and async query handling with LLM synthesis and fallback.
"""
import uuid
from typing import Optional, Callable, Awaitable
from support_assistant.knowledge_base import KnowledgeBase
from support_assistant.retriever import Retriever
from support_assistant.intent_classifier import IntentClassifier
from support_assistant.escalation_engine import EscalationEngine
from support_assistant.response_generator import ResponseGenerator
from support_assistant.ticket_generator import SupportTicket, create_support_ticket
from support_assistant.llm_client import get_configured_llm_callable, call_anthropic_api_async, is_llm_enabled

class SupportAssistant:
    """
    Main Orchestration Class for the NovaCart Customer Support AI.
    Executes Intent Analysis -> Knowledge Retrieval -> Escalation Evaluation -> Response Generation -> Ticket Creation.
    """

    def __init__(
        self,
        kb: Optional[KnowledgeBase] = None,
        llm_call: Optional[Callable[[str], str]] = None,
        async_llm_call: Optional[Callable[[str], Awaitable[str]]] = None
    ):
        self.kb = kb or KnowledgeBase()
        self.retriever = Retriever(self.kb)
        self.intent_classifier = IntentClassifier()
        self.escalation_engine = EscalationEngine()

        active_sync_llm = llm_call or get_configured_llm_callable()
        active_async_llm = async_llm_call or (call_anthropic_api_async if is_llm_enabled() else None)

        self.response_generator = ResponseGenerator(
            llm_call=active_sync_llm,
            async_llm_call=active_async_llm
        )

    def handle_query(
        self,
        query: str,
        session_id: Optional[str] = None,
        ticket_id: Optional[str] = None
    ) -> SupportTicket:
        """
        Synchronous processing of a customer query.
        """
        if not session_id:
            session_id = f"sess-{uuid.uuid4().hex[:8]}"

        clean_query = query.strip()

        # Step 1: Intent & Sentiment Analysis
        intent_res = self.intent_classifier.classify(clean_query)

        # Step 2: Grounded Retrieval with Dense Embeddings
        retrieved_docs = self.retriever.retrieve(clean_query, top_k=3)
        confidence_score = self.retriever.get_confidence_score(clean_query, retrieved_docs)

        # Step 3: Escalation Evaluation
        escalation_decision = self.escalation_engine.evaluate(
            query=clean_query,
            intent_res=intent_res,
            top_docs=retrieved_docs,
            confidence_score=confidence_score
        )

        # Step 4: Response Generation (LLM or Template Fallback)
        ai_response = self.response_generator.generate(
            query=clean_query,
            retrieved_docs=retrieved_docs,
            intent_res=intent_res,
            escalation=escalation_decision
        )

        # Step 5: Support Ticket Generation
        doc_ids = [d.doc_id for d in retrieved_docs]
        doc_titles = [d.title for d in retrieved_docs]

        return create_support_ticket(
            session_id=session_id,
            customer_query=clean_query,
            primary_intent=intent_res.primary_intent,
            matched_intents=intent_res.matched_intents,
            sentiment=intent_res.sentiment,
            urgency=intent_res.urgency,
            confidence_score=confidence_score,
            retrieved_doc_ids=doc_ids,
            retrieved_doc_titles=doc_titles,
            ai_suggested_response=ai_response,
            escalate=escalation_decision.escalate,
            priority=escalation_decision.priority,
            escalation_reason=escalation_decision.escalation_reason,
            assigned_team=escalation_decision.assigned_team,
            ticket_id=ticket_id
        )

    async def handle_query_async(
        self,
        query: str,
        session_id: Optional[str] = None,
        ticket_id: Optional[str] = None
    ) -> SupportTicket:
        """
        Asynchronous non-blocking processing of a customer query.
        """
        if not session_id:
            session_id = f"sess-{uuid.uuid4().hex[:8]}"

        clean_query = query.strip()

        # Step 1: Intent & Sentiment Analysis
        intent_res = self.intent_classifier.classify(clean_query)

        # Step 2: Grounded Retrieval with Dense Embeddings
        retrieved_docs = self.retriever.retrieve(clean_query, top_k=3)
        confidence_score = self.retriever.get_confidence_score(clean_query, retrieved_docs)

        # Step 3: Escalation Evaluation
        escalation_decision = self.escalation_engine.evaluate(
            query=clean_query,
            intent_res=intent_res,
            top_docs=retrieved_docs,
            confidence_score=confidence_score
        )

        # Step 4: Asynchronous Response Generation
        ai_response = await self.response_generator.generate_async(
            query=clean_query,
            retrieved_docs=retrieved_docs,
            intent_res=intent_res,
            escalation=escalation_decision
        )

        # Step 5: Support Ticket Generation
        doc_ids = [d.doc_id for d in retrieved_docs]
        doc_titles = [d.title for d in retrieved_docs]

        return create_support_ticket(
            session_id=session_id,
            customer_query=clean_query,
            primary_intent=intent_res.primary_intent,
            matched_intents=intent_res.matched_intents,
            sentiment=intent_res.sentiment,
            urgency=intent_res.urgency,
            confidence_score=confidence_score,
            retrieved_doc_ids=doc_ids,
            retrieved_doc_titles=doc_titles,
            ai_suggested_response=ai_response,
            escalate=escalation_decision.escalate,
            priority=escalation_decision.priority,
            escalation_reason=escalation_decision.escalation_reason,
            assigned_team=escalation_decision.assigned_team,
            ticket_id=ticket_id
        )
