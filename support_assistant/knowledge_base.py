"""
Grounded Knowledge Base for NovaCart Technologies Inc.
Derived directly from NovaCart Customer Support Policy (NC-POL-2026-V1).
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional

@dataclass
class KnowledgeDocument:
    doc_id: str
    section_number: int
    title: str
    category: str
    keywords: List[str]
    content: str
    key_policies: Dict[str, Any] = field(default_factory=dict)

KNOWLEDGE_DOCUMENTS: List[KnowledgeDocument] = [
    KnowledgeDocument(
        doc_id="DOC-SEC-01",
        section_number=1,
        title="Section 1: Refund & Return Policy",
        category="Refund",
        keywords=[
            "refund", "return", "return window", "unused product", "14 days", 
            "money back", "supervisor approval", "duplicate charge", "damaged item",
            "5000", "100", "reimbursement"
        ],
        content=(
            "NovaCart offers a 14-day return and refund window from the delivery date for all unused "
            "products returned in their original packaging with tags and receipts intact. Once the returned "
            "item is inspected and received at our fulfillment center, refunds are credited back to the "
            "original payment method within 5 to 7 business days. Products that are used, altered, or marked "
            "as final clearance are non-refundable. For high-value refund requests exceeding ₹5,000 (or $100 USD), "
            "mandatory supervisor and finance team verification is required before any credit note or disbursement "
            "is issued. If a customer was charged multiple times for a single order or subscription, customer "
            "support must verify bank transaction logs and forward the case to Billing Support for human adjustment."
        ),
        key_policies={
            "return_window_days": 14,
            "refund_timeframe_days": "5 to 7 business days",
            "high_value_threshold_inr": 5000,
            "high_value_threshold_usd": 100,
            "non_refundable": ["used", "altered", "final clearance"],
            "high_value_action": "Mandatory supervisor and finance verification",
            "duplicate_charge_action": "Forward to Billing Support for human adjustment"
        }
    ),
    KnowledgeDocument(
        doc_id="DOC-SEC-02",
        section_number=2,
        title="Section 2: Shipping & Delivery Policy",
        category="Shipping",
        keywords=[
            "shipping", "delivery time", "standard shipping", "express shipping", 
            "tracking", "dispatch", "transit", "courier", "international shipping",
            "delay", "replacement", "fee waiver"
        ],
        content=(
            "NovaCart offers three tiers of delivery services: Standard Shipping takes 3 to 5 business days "
            "for domestic delivery across all major metro areas. Express Shipping takes 1 to 2 business days "
            "for orders placed before 2:00 PM local time. International Shipping takes 7 to 14 business days "
            "depending on destination customs clearance. Tracking numbers are generated automatically and "
            "sent via email and SMS within 24 hours of order dispatch. If a package is delayed beyond 7 "
            "business days for standard domestic shipping, customers are eligible for a free expedited "
            "replacement or shipping fee waiver upon logistics team investigation."
        ),
        key_policies={
            "standard_shipping_time": "3 to 5 business days",
            "express_shipping_time": "1 to 2 business days (orders before 2:00 PM)",
            "international_shipping_time": "7 to 14 business days",
            "tracking_notification_time": "Within 24 hours of dispatch",
            "delayed_threshold_days": 7,
            "delayed_remedy": "Free expedited replacement or shipping fee waiver"
        }
    ),
    KnowledgeDocument(
        doc_id="DOC-SEC-03",
        section_number=3,
        title="Section 3: Payment & Billing Policy",
        category="Billing",
        keywords=[
            "payment", "billing", "duplicate charge", "double payment", "credit card", 
            "debit card", "upi", "net banking", "invoice", "receipt", "ssl", "utr",
            "bank reference"
        ],
        content=(
            "NovaCart accepts all major Credit/Debit cards (Visa, Mastercard, RuPay, AMEX), UPI, and "
            "Net Banking. All transactions are protected via 256-bit SSL encryption. In the event of a "
            "double or duplicate charge on a subscription or order, the customer should retain the Bank "
            "Reference/UTR number. While the AI assistant can explain the refund process, any financial "
            "adjustment, duplicate charge reimbursement, or invoice correction requires manual human "
            "verification by the Billing Support team to prevent fraud. Approved duplicate charge refunds "
            "will reflect in the customer's bank account within 5 to 7 business days."
        ),
        key_policies={
            "supported_methods": ["Visa", "Mastercard", "RuPay", "AMEX", "UPI", "Net Banking"],
            "security": "256-bit SSL encryption",
            "duplicate_billing_rule": "Customer must provide Bank Reference/UTR number; requires human Billing Support verification",
            "refund_timeline": "5 to 7 business days"
        }
    ),
    KnowledgeDocument(
        doc_id="DOC-SEC-04",
        section_number=4,
        title="Section 4: Account Security & Password Reset",
        category="Account & Security",
        keywords=[
            "password reset", "forgot password", "account hacked", "security breach", 
            "unauthorized access", "two-factor authentication", "2fa", "compromised account",
            "otp", "stolen account", "suspicious transaction"
        ],
        content=(
            "Customers can reset their password independently at any time by navigating to the NovaCart "
            "login page and clicking 'Forgot Password'. A secure 6-digit one-time password (OTP) or reset "
            "link will be sent to the registered email address or phone number. Password reset links expire "
            "after 15 minutes. For security incidents where a customer reports an unauthorized login, "
            "suspicious transaction, data breach, or compromised/hacked account: Support agents and the AI "
            "assistant MUST NOT perform standard password recovery. The account must be flagged for immediate "
            "emergency lockout, and the incident must be escalated to the Security Operations Team with Critical priority."
        ),
        key_policies={
            "standard_reset_method": "Self-service 'Forgot Password' link",
            "otp_expiry_minutes": 15,
            "security_incident_rule": "Do NOT perform standard recovery. Immediate emergency lockout and escalate to Security Operations Team with Critical priority"
        }
    ),
    KnowledgeDocument(
        doc_id="DOC-SEC-05",
        section_number=5,
        title="Section 5: Product Warranty & Technical Troubleshooting",
        category="Technical Support",
        keywords=[
            "warranty", "technical issue", "error code", "err-401", "err-502", "err-503", 
            "app crash", "device compatibility", "troubleshooting", "hardware", "tier-2"
        ],
        content=(
            "All electronic and certified hardware products sold on NovaCart carry a 1-year limited "
            "manufacturer warranty covering defects in materials and workmanship. Common error troubleshooting: "
            "For error 'ERR-401 (Authentication Failure)', users should clear browser cache/app data and log in "
            "again. For error 'ERR-502 / ERR-503 (Gateway Outage)', check system server status at status.novacart.com "
            "and retry after 10 minutes. If a customer reports that standard troubleshooting steps were already "
            "attempted without resolving the issue, the ticket must be escalated to Tier-2 Technical Support along "
            "with system logs and device details."
        ),
        key_policies={
            "warranty_period": "1-year limited manufacturer warranty",
            "err_401_action": "Clear browser cache/app data and re-login",
            "err_502_503_action": "Check status.novacart.com and retry after 10 minutes",
            "failed_troubleshooting_escalation": "Escalate to Tier-2 Technical Support with logs"
        }
    ),
    KnowledgeDocument(
        doc_id="DOC-SEC-06",
        section_number=6,
        title="Section 6: Escalation Rules & Human Agent Handover Protocols",
        category="Escalation",
        keywords=[
            "escalation", "human agent", "supervisor", "transfer", "customer representative", 
            "critical support", "handover", "confidence score", "outage"
        ],
        content=(
            "The AI Resolution Assistant must escalate conversations and create structured support tickets "
            "under the following strict criteria: 1. AI confidence score falls below 75%. 2. Customer reports "
            "account hacking, fraud, unauthorized charges, or security breaches (Route to Security Operations). "
            "3. Customer requests a refund exceeding ₹5,000 ($100 USD) or reports duplicate billing (Route to "
            "Billing Support). 4. Customer explicitly requests to speak with a human support representative. "
            "5. Customer has already attempted the recommended troubleshooting steps and the issue persists "
            "(Route to Tier-2 Tech Support). 6. The customer question is outside the scope of the NovaCart knowledge "
            "base document (Route to General Customer Care). 7. Customer reports a severe platform outage or major "
            "service disruption."
        ),
        key_policies={
            "confidence_threshold": 0.75,
            "escalation_triggers": [
                "Low AI Confidence (<75%)",
                "Security breach / Account hacking / Fraud",
                "High-value refund (>₹5000 / >$100) or Duplicate billing",
                "Explicit human agent request",
                "Persistent troubleshooting failure",
                "Out of scope of knowledge base",
                "Severe platform outage"
            ]
        }
    ),
    KnowledgeDocument(
        doc_id="DOC-SEC-07",
        section_number=7,
        title="Section 7: General Order Modifications & FAQ",
        category="General Question",
        keywords=[
            "cancel order", "change address", "order modification", "international tax", 
            "custom duties", "faq", "packed", "dispatched"
        ],
        content=(
            "Orders may be cancelled or modified (such as updating shipping address) within 2 hours of placement "
            "directly from the 'My Orders' portal before processing begins. Once an order enters the 'Packed' "
            "or 'Dispatched' stage, address modifications are no longer possible and the package must be received "
            "or refused upon delivery. Regarding International Taxes: NovaCart does not provide international "
            "tax exemption guidance, tax advisory, or custom duty rebates; customers are advised to check with "
            "their local jurisdictional customs and tax authorities."
        ),
        key_policies={
            "order_modification_window_hours": 2,
            "cutoff_stages": ["Packed", "Dispatched"],
            "tax_advisory_policy": "No tax exemption guidance or rebates provided; consult local authorities"
        }
    )
]

class KnowledgeBase:
    """Manages knowledge base documents and direct lookup."""
    def __init__(self, docs: Optional[List[KnowledgeDocument]] = None):
        self.docs = docs or KNOWLEDGE_DOCUMENTS
        self.doc_map = {doc.doc_id: doc for doc in self.docs}

    def get_all_documents(self) -> List[KnowledgeDocument]:
        return self.docs

    def get_document_by_id(self, doc_id: str) -> Optional[KnowledgeDocument]:
        return self.doc_map.get(doc_id)

    def get_documents_by_category(self, category: str) -> List[KnowledgeDocument]:
        return [doc for doc in self.docs if doc.category.lower() == category.lower()]
