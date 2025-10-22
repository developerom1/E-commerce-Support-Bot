import json
from .faq_data import KNOWLEDGE_BASE

MOCK_ORDERS = {
    "ORD12345": {"status": "Shipped", "estimated_delivery": "2 days"},
    "ORD67890": {"status": "Processing", "estimated_delivery": "5 days"},
}


def get_order_status(order_number: str) -> str:
    """Use this function to get the status of an order.

    Args:
        order_number (str): The order number to look up.
    """
    order_info = MOCK_ORDERS.get(order_number, {})
    if not order_info:
        return json.dumps({"error": f"Order {order_number} not found."})
    return json.dumps(order_info)


def process_return_request(order_number: str, reason: str) -> str:
    """Use this function to process a return request for an order.

    Args:
        order_number (str): The order number to process the return for.
        reason (str): The reason for the return.
    """
    if order_number not in MOCK_ORDERS:
        return json.dumps({"error": f"Order {order_number} not found."})
    return json.dumps(
        {"status": "Return initiated", "order_number": order_number, "reason": reason}
    )


def search_faq(query: str) -> str:
    """Use this function to search the FAQ knowledge base for answers to customer questions.

    Args:
        query (str): The user's question or search query.
    """
    query_lower = query.lower()
    for key, data in KNOWLEDGE_BASE.items():
        if query_lower in data["question"].lower() or any(
            (word in query_lower for word in key.split("_"))
        ):
            return json.dumps({"question": data["question"], "answer": data["answer"]})
    return json.dumps(
        {
            "answer": "I couldn't find an answer to your question in our knowledge base. Would you like to speak to a human agent?"
        }
    )


def analyze_sentiment(message: str) -> str:
    """Analyzes the sentiment of a message to determine if it's positive, neutral, or negative.
    This tool is for internal use to flag conversations for review.

    Args:
        message (str): The message to analyze.
    """
    negative_keywords = [
        "angry",
        "frustrated",
        "unhappy",
        "terrible",
        "horrible",
        "worst",
    ]
    if any((keyword in message.lower() for keyword in negative_keywords)):
        return "negative"
    return "neutral"