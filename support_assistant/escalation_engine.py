"""
Escalation Engine for NovaCart AI Resolution Assistant.
Strictly implements the 7 mandatory escalation rules from Section 6 of NC-POL-2026-V1.
"""
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from support_assistant.intent_classifier import IntentResult
from support_assistant.retriever import RetrievedDoc

@dataclass
class EscalationDecision:
    escalate: bool
    priority: str          # low, medium, high, critical
    assigned_team: str     # Security Operations, Billing Support, Tier-2 Technical Support, Logistics Support, General Customer Care, Automated AI
    escalation_reason: Optional[str]
    rule_triggered: Optional[str]

class EscalationEngine:
    """Evaluates customer interactions against NovaCart Section 6 Escalation Protocols."""

    def evaluate(
        self,
        query: str,
        intent_res: IntentResult,
        top_docs: List[RetrievedDoc],
        confidence_score: float
    ) -> EscalationDecision:
        q_lower = query.lower()
        entities = intent_res.extracted_entities

        # Rule 2: Account Hacking, Fraud, Security Breach, Compromised Account
        # Strict Rule from Section 4 & Section 6
        is_security_incident = (
            "hack" in q_lower 
            or "compromised" in q_lower 
            or "security breach" in q_lower 
            or "unauthorized" in q_lower 
            or "stolen account" in q_lower
            or "suspicious transaction" in q_lower
            or (intent_res.primary_intent == "account_security" and "forgot password" not in q_lower and "reset" not in q_lower)
        )
        if is_security_incident:
            return EscalationDecision(
                escalate=True,
                priority="critical",
                assigned_team="Security Operations",
                escalation_reason="Rule 2: Customer reported security incident / account compromise. Emergency lockout required.",
                rule_triggered="Rule 2: Security Breach / Account Hacked"
            )

        # Rule 7: Platform Outage / Major Service Disruption
        is_outage = (
            "outage" in q_lower 
            or "servers are down" in q_lower 
            or "major outage" in q_lower 
            or "platform down" in q_lower 
            or "system crash across" in q_lower
        )
        if is_outage:
            return EscalationDecision(
                escalate=True,
                priority="critical",
                assigned_team="Tier-2 Technical Support",
                escalation_reason="Rule 7: Customer reported severe platform outage or major service disruption.",
                rule_triggered="Rule 7: Platform Outage"
            )

        # Rule 3: High-value refund (>₹5000 / >$100 USD) OR Duplicate Billing
        amount_inr = entities.get("amount_inr", 0)
        amount_usd = entities.get("amount_usd", 0)
        is_high_value_refund = (
            (amount_inr > 5000 or amount_usd > 100) 
            and ("refund" in q_lower or "return" in q_lower or intent_res.primary_intent == "refund_return")
        )
        is_duplicate_billing = (
            "duplicate charge" in q_lower 
            or "double charge" in q_lower 
            or "charged twice" in q_lower 
            or "deducted twice" in q_lower
            or (intent_res.primary_intent == "payment_billing" and "double" in q_lower)
        )

        if is_high_value_refund or is_duplicate_billing:
            reason = (
                f"Rule 3: High-value refund (INR {amount_inr}/USD {amount_usd}) exceeds threshold" 
                if is_high_value_refund 
                else "Rule 3: Duplicate billing / double charge reported requiring human verification"
            )
            return EscalationDecision(
                escalate=True,
                priority="high",
                assigned_team="Billing Support",
                escalation_reason=reason,
                rule_triggered="Rule 3: High-Value Refund / Duplicate Billing"
            )

        # Rule 5: Troubleshooting Already Attempted & Issue Persists
        if entities.get("troubleshooting_already_attempted") or (
            intent_res.primary_intent == "technical_support" and (
                "still" in q_lower or "not working" in q_lower or "already" in q_lower
            )
        ):
            return EscalationDecision(
                escalate=True,
                priority="high",
                assigned_team="Tier-2 Technical Support",
                escalation_reason="Rule 5: Standard troubleshooting steps were already attempted without resolving the issue.",
                rule_triggered="Rule 5: Persistent Technical Issue"
            )

        # Rule 4: Explicit Human Agent Request
        if "human_agent_request" in intent_res.matched_intents or any(
            phrase in q_lower for phrase in ["talk to human", "speak with agent", "human representative", "transfer me", "supervisor"]
        ):
            # Route to contextually relevant team or General Customer Care
            team = "General Customer Care"
            if intent_res.primary_intent == "payment_billing":
                team = "Billing Support"
            elif intent_res.primary_intent == "shipping_delivery":
                team = "Logistics Support"
            elif intent_res.primary_intent == "technical_support":
                team = "Tier-2 Technical Support"

            return EscalationDecision(
                escalate=True,
                priority="medium",
                assigned_team=team,
                escalation_reason="Rule 4: Customer explicitly requested human representative handover.",
                rule_triggered="Rule 4: Explicit Human Agent Request"
            )

        # Rule 1 & Rule 6: Confidence < 75% OR Question is Out of Scope
        if confidence_score < 0.75 or (not top_docs or top_docs[0].score < 0.15):
            return EscalationDecision(
                escalate=True,
                priority="medium",
                assigned_team="General Customer Care",
                escalation_reason=f"Rule 1 & 6: AI confidence score ({confidence_score:.2f} < 0.75) or query out of knowledge base scope.",
                rule_triggered="Rule 1/6: Low Confidence / Out of Scope"
            )

        # Routine / Self-Service Resolution (No Escalation)
        team_mapping = {
            "shipping_delivery": "Logistics Support",
            "refund_return": "General Customer Care",
            "payment_billing": "Billing Support",
            "account_security": "Security Operations",
            "technical_support": "Tier-2 Technical Support",
            "order_modification": "General Customer Care",
            "general_faq": "General Customer Care"
        }

        assigned_team = team_mapping.get(intent_res.primary_intent, "General Customer Care")

        return EscalationDecision(
            escalate=False,
            priority="low",
            assigned_team=assigned_team,
            escalation_reason=None,
            rule_triggered=None
        )
