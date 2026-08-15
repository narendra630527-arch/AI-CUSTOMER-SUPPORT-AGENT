"""
Response Generation Engine for NovaCart AI Customer Support (Phase 3).
Strictly grounded in NovaCart Customer Support Policy.
Supports template-based assembly, synchronous LLM synthesis, and async non-blocking LLM execution.
"""
from typing import List, Optional, Callable, Awaitable, Any
import asyncio
from support_assistant.intent_classifier import IntentResult
from support_assistant.retriever import RetrievedDoc
from support_assistant.escalation_engine import EscalationDecision

class ResponseGenerator:
    """Generates grounded responses adhering strictly to NovaCart policy."""

    def __init__(
        self,
        llm_call: Optional[Callable[[str], str]] = None,
        async_llm_call: Optional[Callable[[str], Awaitable[str]]] = None
    ):
        self.llm_call = llm_call
        self.async_llm_call = async_llm_call

    def build_grounded_prompt(
        self,
        query: str,
        retrieved_docs: List[RetrievedDoc],
        intent_res: IntentResult,
        escalation: EscalationDecision
    ) -> str:
        context_blocks = []
        for i, doc in enumerate(retrieved_docs, 1):
            context_blocks.append(f"--- Document [{i}]: {doc.title} (ID: {doc.doc_id}) ---\n{doc.content}")

        context_str = "\n\n".join(context_blocks)

        prompt = f"""You are the official NovaCart Customer Support AI Assistant.
Your task is to provide a helpful, polite, and strictly grounded response to the customer.

GROUNDING RULES:
1. Base your answer ONLY on the provided Policy Context below.
2. NEVER invent policies, numbers, fees, or timelines not present in the context.
3. If an issue requires human agent handover (Escalation = True), reassure the customer that their request has been prioritized and assigned to {escalation.assigned_team}. Do not mention internal scoring or confidence percentages.
4. Keep the tone empathetic, professional, clear, and concise.

POLICY CONTEXT:
{context_str}

CUSTOMER QUERY:
"{query}"

PRIMARY INTENT: {intent_res.primary_intent}
ESCALATION STATUS: {"Escalated to " + escalation.assigned_team if escalation.escalate else "Standard Resolution"}

Provide the final customer-facing response:"""
        return prompt

    def generate_template_response(
        self,
        query: str,
        retrieved_docs: List[RetrievedDoc],
        intent_res: IntentResult,
        escalation: EscalationDecision
    ) -> str:
        q_lower = query.lower()

        # 1. Security Incident Response
        if escalation.rule_triggered == "Rule 2: Security Breach / Account Hacked":
            return (
                "⚠️ We take account security extremely seriously. Because you reported an unauthorized or "
                "compromised account issue, our standard password recovery has been suspended, and your account "
                "is being placed in emergency protective lockout. Your case has been immediately escalated to "
                "our Security Operations Team with Critical priority. A security specialist will contact you "
                "shortly via your verified communication channel."
            )

        # 2. Duplicate Billing / High-Value Refund
        if escalation.rule_triggered == "Rule 3: High-Value Refund / Duplicate Billing":
            if "duplicate" in q_lower or "double" in q_lower or "twice" in q_lower:
                return (
                    "Thank you for notifying us about the duplicate charge. Under NovaCart's Payment & Billing Policy, "
                    "all duplicate charge adjustments require manual verification by our Billing Support team to prevent "
                    "discrepancies. Please retain your Bank Reference / UTR number for verification. Once approved, refunds "
                    "reflect in your bank account within 5 to 7 business days. Your ticket has been transferred directly "
                    "to Billing Support for priority review."
                )
            else:
                return (
                    "Thank you for contacting NovaCart Support. For high-value refund requests exceeding ₹5,000 / $100 USD, "
                    "our policy requires mandatory supervisor and finance team verification before credit notes or disbursements "
                    "are processed. We have created a high-priority ticket and assigned it to our Billing & Finance Support team."
                )

        # 3. Persistent Technical Troubleshooting
        if escalation.rule_triggered == "Rule 5: Persistent Technical Issue":
            return (
                "Thank you for letting us know that you have already attempted the initial troubleshooting steps. "
                "Because the issue persists, we have escalated your case to our Tier-2 Technical Support team along with "
                "your details so our specialized engineers can investigate."
            )

        # 4. Explicit Human Agent Request
        if escalation.rule_triggered == "Rule 4: Explicit Human Agent Request":
            return (
                f"Certainly! I am transferring your conversation to a representative from our {escalation.assigned_team}. "
                "A specialist will be with you shortly to assist you directly."
            )

        # 5. Low Confidence / Out of Scope
        if escalation.rule_triggered == "Rule 1/6: Low Confidence / Out of Scope":
            return (
                "Thank you for reaching out to NovaCart Support. To ensure you receive accurate assistance for this specific request, "
                "I have forwarded your inquiry to our General Customer Care team. A support representative will follow up with you shortly."
            )

        # Standard Policy Responses (Self-Service / Routine)
        if intent_res.primary_intent == "refund_return":
            return (
                "Under NovaCart's Refund & Return Policy, you have a 14-day window from the delivery date to return any "
                "unused products in their original packaging with tags and receipts intact. Once the item is received and "
                "inspected at our fulfillment center, your refund will be credited back to your original payment method "
                "within 5 to 7 business days. (Note: Used, altered, or final clearance items are non-refundable)."
            )

        if intent_res.primary_intent == "shipping_delivery":
            if "express" in q_lower:
                return (
                    "NovaCart Express Shipping takes 1 to 2 business days for orders placed before 2:00 PM local time. "
                    "Tracking numbers are generated automatically and sent via email and SMS within 24 hours of order dispatch."
                )
            elif "international" in q_lower:
                return (
                    "NovaCart International Shipping typically takes 7 to 14 business days, depending on destination "
                    "customs clearance. Tracking numbers are sent via SMS and email within 24 hours of dispatch."
                )
            elif "delay" in q_lower:
                return (
                    "If a domestic standard shipment is delayed beyond 7 business days, you are eligible for a free "
                    "expedited replacement or a shipping fee waiver upon logistics team review. Tracking information is "
                    "sent within 24 hours of order dispatch."
                )
            else:
                return (
                    "NovaCart offers three tiers of delivery: Standard Shipping takes 3 to 5 business days for domestic "
                    "delivery across major metro areas; Express Shipping takes 1 to 2 business days (for orders placed "
                    "before 2:00 PM); and International Shipping takes 7 to 14 business days. Tracking details are sent "
                    "via email and SMS within 24 hours of dispatch."
                )

        if intent_res.primary_intent == "technical_support":
            if "err-401" in q_lower:
                return (
                    "For error 'ERR-401 (Authentication Failure)', please clear your browser cache/app data and log in again. "
                    "If the issue persists, please let us know so our Tier-2 Technical Support team can assist you."
                )
            elif "err-502" in q_lower or "err-503" in q_lower:
                return (
                    "For errors 'ERR-502' or 'ERR-503' (Gateway Outage), please check our server status at "
                    "status.novacart.com and retry after 10 minutes."
                )
            elif "warranty" in q_lower:
                return (
                    "All electronic and certified hardware products sold on NovaCart carry a 1-year limited manufacturer "
                    "warranty covering defects in materials and workmanship."
                )

        if intent_res.primary_intent == "order_modification":
            if "tax" in q_lower or "custom" in q_lower or "duty" in q_lower:
                return (
                    "Regarding International Taxes: NovaCart does not provide international tax exemption guidance, tax "
                    "advisory, or custom duty rebates. Customers are advised to check directly with their local jurisdictional "
                    "customs and tax authorities."
                )
            else:
                return (
                    "You may cancel or modify orders (such as updating the shipping address) within 2 hours of placement "
                    "directly from your 'My Orders' portal before processing begins. Once an order enters the 'Packed' "
                    "or 'Dispatched' stage, address modifications are no longer possible, and the package must be received "
                    "or refused upon delivery."
                )

        if intent_res.primary_intent == "account_security":
            return (
                "You can reset your NovaCart password at any time by visiting the login page and clicking 'Forgot Password'. "
                "A secure 6-digit OTP or reset link will be sent to your registered email address or phone number (valid for 15 minutes)."
            )

        if intent_res.primary_intent == "payment_billing":
            return (
                "NovaCart accepts Visa, Mastercard, RuPay, AMEX, UPI, and Net Banking, all secured with 256-bit SSL encryption. "
                "For payment issues or duplicate charges, please have your Bank Reference / UTR number ready so our team can assist."
            )

        # Fallback to top retrieved document
        if retrieved_docs:
            return (
                f"Based on NovaCart Policy ({retrieved_docs[0].title}):\n"
                f"{retrieved_docs[0].content}"
            )

        return (
            "Thank you for contacting NovaCart Support. Please let us know how we can assist you with your orders, "
            "shipping, returns, or technical inquiries."
        )

    def generate(
        self,
        query: str,
        retrieved_docs: List[RetrievedDoc],
        intent_res: IntentResult,
        escalation: EscalationDecision
    ) -> str:
        """Synchronous response generation."""
        if self.llm_call is not None:
            prompt = self.build_grounded_prompt(query, retrieved_docs, intent_res, escalation)
            try:
                llm_response = self.llm_call(prompt)
                if llm_response and len(llm_response.strip()) > 10:
                    return llm_response.strip()
            except Exception:
                # Fallback to template on LLM failure
                pass

        return self.generate_template_response(query, retrieved_docs, intent_res, escalation)

    async def generate_async(
        self,
        query: str,
        retrieved_docs: List[RetrievedDoc],
        intent_res: IntentResult,
        escalation: EscalationDecision
    ) -> str:
        """Asynchronous non-blocking response generation."""
        if self.async_llm_call is not None:
            prompt = self.build_grounded_prompt(query, retrieved_docs, intent_res, escalation)
            try:
                llm_response = await self.async_llm_call(prompt)
                if llm_response and len(llm_response.strip()) > 10:
                    return llm_response.strip()
            except Exception:
                pass
        elif self.llm_call is not None:
            # Run sync llm_call in thread pool
            prompt = self.build_grounded_prompt(query, retrieved_docs, intent_res, escalation)
            try:
                llm_response = await asyncio.to_thread(self.llm_call, prompt)
                if llm_response and len(llm_response.strip()) > 10:
                    return llm_response.strip()
            except Exception:
                pass

        return self.generate_template_response(query, retrieved_docs, intent_res, escalation)
