"""
Intent and Sentiment Classification Engine for NovaCart Support.
"""
import re
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class IntentResult:
    primary_intent: str
    matched_intents: List[str]
    sentiment: str  # positive, neutral, frustrated, angry, urgent
    urgency: str    # low, medium, high, critical
    extracted_entities: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 0.85

class IntentClassifier:
    """Classifies user queries into intents, extracts entities, and scores sentiment/urgency."""

    INTENT_PATTERNS = {
        "account_security": [
            r"\b(hack|hacked|compromised|stolen|unauthorized|breach|security|fraud|2fa|suspicious)\b",
            r"\b(password reset|forgot password|otp|login failure|locked out)\b"
        ],
        "payment_billing": [
            r"\b(double charge|duplicate charge|charged twice|billing|invoice|payment failed|bank reference|utr|credit card charge)\b",
            r"\b(deducted twice|overcharged)\b"
        ],
        "refund_return": [
            r"\b(refund|return|money back|replace product|damaged product|defective product|reimbursement|clearance return)\b",
            r"\b(return window|send back)\b"
        ],
        "shipping_delivery": [
            r"\b(shipping|delivery|where is my package|track|tracking|courier|dispatch|transit|delayed delivery|not delivered)\b",
            r"\b(express shipping|standard shipping|international shipping)\b"
        ],
        "technical_support": [
            r"\b(err-401|err-502|err-503|error code|crash|bug|glitch|not working|authentication failure|gateway outage|troubleshooting)\b",
            r"\b(tried clearing cache|attempted troubleshooting|already tried)\b"
        ],
        "order_modification": [
            r"\b(cancel order|change address|modify order|update address|wrong address|change items)\b"
        ],
        "human_agent_request": [
            r"\b(human|representative|agent|supervisor|real person|manager|talk to someone|speak to a person)\b"
        ]
    }

    SENTIMENT_PATTERNS = {
        "angry": [r"\b(furious|horrible|terrible|scam|worst|unacceptable|lawyer|sue|threat|pathetic|disgusted)\b"],
        "frustrated": [r"\b(annoyed|tired|waiting forever|still not working|ridiculous|already tried|disappointed|waste of time)\b"],
        "urgent": [r"\b(immediately|urgent|emergency|asap|right now|critical|stolen|hacked|breach)\b"],
        "positive": [r"\b(thank you|thanks|great|helpful|awesome|appreciate)\b"]
    }

    def extract_entities(self, query: str) -> Dict[str, Any]:
        entities: Dict[str, Any] = {}
        
        # Extract currency / monetary amounts
        # e.g., ₹5000, 5,000 INR, $100, 100 USD, 6000 rupees
        inr_match = re.search(r'(?:₹|rs\.?|inr)\s*([\d,]+)', query, re.IGNORECASE)
        usd_match = re.search(r'(?:\$|usd)\s*([\d,]+)', query, re.IGNORECASE)
        num_amount_match = re.search(r'([\d,]+)\s*(?:rupees|inr|dollars|usd)', query, re.IGNORECASE)

        amount_inr = None
        amount_usd = None

        if inr_match:
            try:
                amount_inr = float(inr_match.group(1).replace(',', ''))
            except ValueError:
                pass
        elif num_amount_match and ('rupee' in query.lower() or 'inr' in query.lower()):
            try:
                amount_inr = float(num_amount_match.group(1).replace(',', ''))
            except ValueError:
                pass

        if usd_match:
            try:
                amount_usd = float(usd_match.group(1).replace(',', ''))
            except ValueError:
                pass
        elif num_amount_match and ('dollar' in query.lower() or 'usd' in query.lower()):
            try:
                amount_usd = float(num_amount_match.group(1).replace(',', ''))
            except ValueError:
                pass

        if amount_inr is not None:
            entities["amount_inr"] = amount_inr
        if amount_usd is not None:
            entities["amount_usd"] = amount_usd

        # Extract Error Codes (ERR-401, ERR-502, ERR-503)
        err_matches = re.findall(r'\b(ERR-\d{3})\b', query, re.IGNORECASE)
        if err_matches:
            entities["error_codes"] = [e.upper() for e in err_matches]

        # Extract Days / Hours Mentioned
        days_match = re.findall(r'(\d+)\s*(?:days?|business days?)', query, re.IGNORECASE)
        if days_match:
            entities["days_mentioned"] = [int(d) for d in days_match]

        hours_match = re.findall(r'(\d+)\s*hours?', query, re.IGNORECASE)
        if hours_match:
            entities["hours_mentioned"] = [int(h) for h in hours_match]

        # Check for Bank Reference / UTR
        utr_match = re.search(r'\b(?:utr|reference\s*no\.?|ref)\s*[:#]?\s*([a-zA-Z0-9]+)\b', query, re.IGNORECASE)
        if utr_match:
            entities["utr_number"] = utr_match.group(1)

        # Check if already attempted troubleshooting
        if re.search(r'\b(already (?:tried|cleared|attempted)|still (?:not working|persists)|troubleshooting failed)\b', query, re.IGNORECASE):
            entities["troubleshooting_already_attempted"] = True

        return entities

    def classify_sentiment(self, query: str) -> str:
        q_lower = query.lower()
        for sentiment, patterns in self.SENTIMENT_PATTERNS.items():
            for p in patterns:
                if re.search(p, q_lower):
                    return sentiment
        return "neutral"

    def classify_urgency(self, query: str, sentiment: str, entities: Dict[str, Any]) -> str:
        q_lower = query.lower()
        if (
            "hacked" in q_lower 
            or "security breach" in q_lower 
            or "stolen" in q_lower 
            or "unauthorized" in q_lower
            or sentiment == "urgent"
        ):
            return "critical"
        
        if (
            sentiment == "angry"
            or entities.get("amount_inr", 0) > 5000
            or entities.get("amount_usd", 0) > 100
            or "duplicate charge" in q_lower
            or "double charge" in q_lower
            or entities.get("troubleshooting_already_attempted")
        ):
            return "high"
        
        if sentiment == "frustrated" or "delay" in q_lower:
            return "medium"

        return "low"

    def classify(self, query: str) -> IntentResult:
        matched: List[str] = []
        q_lower = query.lower()

        for intent, patterns in self.INTENT_PATTERNS.items():
            for p in patterns:
                if re.search(p, q_lower):
                    if intent not in matched:
                        matched.append(intent)
                    break

        if not matched:
            primary_intent = "general_faq"
            matched = ["general_faq"]
        else:
            # Prioritize critical intents like account_security or human_agent_request
            priority_order = [
                "account_security", 
                "human_agent_request", 
                "payment_billing", 
                "refund_return", 
                "technical_support", 
                "order_modification", 
                "shipping_delivery"
            ]
            primary_intent = matched[0]
            for p_intent in priority_order:
                if p_intent in matched:
                    primary_intent = p_intent
                    break

        entities = self.extract_entities(query)
        sentiment = self.classify_sentiment(query)
        urgency = self.classify_urgency(query, sentiment, entities)

        return IntentResult(
            primary_intent=primary_intent,
            matched_intents=matched,
            sentiment=sentiment,
            urgency=urgency,
            extracted_entities=entities,
            confidence=0.90 if len(matched) > 0 and primary_intent != "general_faq" else 0.70
        )
