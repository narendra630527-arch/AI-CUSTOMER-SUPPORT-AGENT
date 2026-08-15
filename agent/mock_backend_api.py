"""
Mock Backend API functions representing live production services for order tracking, account info, and refund checks.
"""
import re
from typing import Dict, Any, Optional

# Mock database records for live testing
MOCK_ORDERS = {
    "ORD-99231": {
        "order_id": "ORD-99231",
        "customer_name": "Alice Smith",
        "status": "In Transit",
        "carrier": "FedEx Express",
        "tracking_number": "FX-881923011",
        "estimated_delivery": "Tomorrow by 5:00 PM",
        "items": ["NovaCart Wireless Headphones"],
        "total_amount": 129.99
    },
    "ORD-10482": {
        "order_id": "ORD-10482",
        "customer_name": "Bob Jones",
        "status": "Delivered",
        "delivered_date": "2026-08-10",
        "carrier": "UPS Ground",
        "items": ["Ergonomic Desk Chair"],
        "total_amount": 249.00
    },
    "ORD-55410": {
        "order_id": "ORD-55410",
        "customer_name": "Charlie Brown",
        "status": "Processing",
        "carrier": "Pending Assignment",
        "estimated_delivery": "3-5 Business Days",
        "items": ["USB-C Charging Hub"],
        "total_amount": 35.50
    }
}

MOCK_ACCOUNTS = {
    "CUST-001": {
        "customer_id": "CUST-001",
        "name": "Alice Smith",
        "email": "alice@example.com",
        "membership": "Gold VIP",
        "rewards_points": 450,
        "active_orders": 1
    },
    "CUST-002": {
        "customer_id": "CUST-002",
        "name": "Bob Jones",
        "email": "bob@example.com",
        "membership": "Standard",
        "rewards_points": 120,
        "active_orders": 0
    }
}

class MockBackendAPI:
    @staticmethod
    def extract_order_id(query: str) -> Optional[str]:
        """
        Extracts order ID matching ORD-XXXXX or digits pattern from user query string.
        """
        match = re.search(r"\b(ORD-\d{5}|\d{5})\b", query, re.IGNORECASE)
        if match:
            raw = match.group(1).upper()
            return raw if raw.startswith("ORD-") else f"ORD-{raw}"
        return None

    @staticmethod
    def extract_customer_id(query: str) -> Optional[str]:
        """
        Extracts customer ID matching CUST-XXX from query string.
        """
        match = re.search(r"\b(CUST-\d{3})\b", query, re.IGNORECASE)
        if match:
            return match.group(1).upper()
        return None

    @classmethod
    def get_order_status(cls, order_id: str) -> Dict[str, Any]:
        """
        Returns live order status data.
        """
        order = MOCK_ORDERS.get(order_id)
        if order:
            return {
                "found": True,
                "data": order,
                "formatted_text": (
                    f"Order #{order['order_id']} ({', '.join(order['items'])})\n"
                    f"• Status: {order['status']}\n"
                    f"• Carrier: {order['carrier']}\n"
                    f"• Estimated/Delivered: {order.get('estimated_delivery', order.get('delivered_date'))}\n"
                    f"• Total: ${order['total_amount']:.2f}"
                )
            }
        return {
            "found": False,
            "order_id": order_id,
            "formatted_text": f"Order #{order_id} could not be found in the live backend system."
        }

    @classmethod
    def get_account_info(cls, customer_id: str) -> Dict[str, Any]:
        """
        Returns live customer account information.
        """
        acc = MOCK_ACCOUNTS.get(customer_id)
        if acc:
            return {
                "found": True,
                "data": acc,
                "formatted_text": (
                    f"Account #{acc['customer_id']} ({acc['name']})\n"
                    f"• Email: {acc['email']}\n"
                    f"• Membership Level: {acc['membership']}\n"
                    f"• Rewards Balance: {acc['rewards_points']} pts\n"
                    f"• Active Orders: {acc['active_orders']}"
                )
            }
        return {
            "found": False,
            "customer_id": customer_id,
            "formatted_text": f"Customer account #{customer_id} was not found."
        }

    @classmethod
    def check_refund_eligibility(cls, order_id: str) -> Dict[str, Any]:
        """
        Evaluates refund eligibility live based on purchase date and item status.
        """
        order = MOCK_ORDERS.get(order_id)
        if not order:
            return {
                "eligible": False,
                "reason": f"Order #{order_id} not found.",
                "formatted_text": f"Order #{order_id} was not found in our records."
            }

        if order["status"] == "Delivered":
            return {
                "eligible": True,
                "order_id": order_id,
                "max_refund_amount": order["total_amount"],
                "formatted_text": f"Order #{order_id} was delivered on {order.get('delivered_date')} and is eligible for a full refund of ${order['total_amount']:.2f} within the 14-day window."
            }
        elif order["status"] in ["Processing", "In Transit"]:
            return {
                "eligible": True,
                "order_id": order_id,
                "max_refund_amount": order["total_amount"],
                "formatted_text": f"Order #{order_id} is currently {order['status']}. You can request an immediate cancellation and full refund of ${order['total_amount']:.2f} before it reaches final delivery."
            }
        else:
            return {
                "eligible": False,
                "order_id": order_id,
                "formatted_text": f"Order #{order_id} is not eligible for automatic online refund."
            }
