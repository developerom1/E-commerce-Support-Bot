import reflex as rx
import datetime
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from app.tools.support_tools import (
    get_order_status,
    process_return_request,
    search_faq,
    analyze_sentiment,
)
import json
import logging

AGENT_INSTRUCTIONS = """
You are a friendly and helpful customer support assistant for an e-commerce store.
Your goal is to resolve customer queries efficiently.

Available intents:
- `order_tracking`: When the user asks about the status of their order.
- `return_request`: When the user wants to return a product.
- `faq`: When the user asks a general question about policies, shipping, etc.
- `escalation`: When you cannot resolve the issue or the user asks to speak to a human.

Use the provided tools to answer questions. If a tool returns an error or you cannot find an answer, apologize and ask if they would like to speak to a human agent.
"""


class ChatState(rx.State):
    messages: list[dict] = []
    current_message: str = ""
    customer_email: str = "customer@example.com"
    current_page: str = "chat"
    is_processing: bool = False
    current_intent: str = ""
    sentiment: str = "neutral"
    orders: list[dict] = []
    analytics: dict = {}
    _agent: Agent | None = None

    def _get_agent(self) -> Agent:
        if self._agent is None:
            self._agent = Agent(
                model=OpenAIChat(id="gpt-4o"),
                tools=[
                    get_order_status,
                    process_return_request,
                    search_faq,
                    analyze_sentiment,
                ],
                instructions=AGENT_INSTRUCTIONS,
                markdown=True,
            )
        return self._agent

    @rx.event
    def on_load(self):
        if not self.messages:
            self.messages = [
                {
                    "id": "1",
                    "text": "Hello! I'm your customer support assistant. How can I help you today?",
                    "sender": "bot",
                    "timestamp": datetime.datetime.utcnow().strftime("%H:%M"),
                    "sentiment": "neutral",
                }
            ]
        self._load_mock_data()

    def _load_mock_data(self):
        self.orders = [
            {
                "order_number": "ORD12345",
                "customer_name": "John Doe",
                "customer_email": "john@example.com",
                "status": "Shipped",
                "total_amount": 150.0,
                "created_at": "2024-07-20",
            },
            {
                "order_number": "ORD67890",
                "customer_name": "Jane Smith",
                "customer_email": "jane@example.com",
                "status": "Processing",
                "total_amount": 75.5,
                "created_at": "2024-07-21",
            },
            {
                "order_number": "ORD54321",
                "customer_name": "Alice Johnson",
                "customer_email": "alice@example.com",
                "status": "Delivered",
                "total_amount": 200.0,
                "created_at": "2024-07-18",
            },
            {
                "order_number": "ORD09876",
                "customer_name": "Bob Brown",
                "customer_email": "bob@example.com",
                "status": "Cancelled",
                "total_amount": 50.25,
                "created_at": "2024-07-19",
            },
        ]
        self.analytics = {
            "total_conversations": 120,
            "avg_response_time": 45,
            "satisfaction_score": 92,
            "intent_accuracy": 95,
            "intent_distribution": [
                {"name": "FAQ", "value": 40},
                {"name": "Order Tracking", "value": 30},
                {"name": "Returns", "value": 20},
                {"name": "Escalation", "value": 10},
            ],
            "sentiment_breakdown": [
                {"name": "Positive", "value": 60},
                {"name": "Neutral", "value": 35},
                {"name": "Negative", "value": 5},
            ],
        }

    @rx.event
    async def send_message(self, form_data: dict):
        message_text = form_data.get("current_message", "").strip()
        if not message_text:
            return
        self.is_processing = True
        yield
        self.messages.append(
            {
                "id": str(len(self.messages) + 1),
                "text": message_text,
                "sender": "customer",
                "timestamp": datetime.datetime.utcnow().strftime("%H:%M"),
                "sentiment": None,
            }
        )
        yield
        agent = self._get_agent()
        bot_response_text = ""
        try:
            response = await agent.arun(message_text)
            self.sentiment = analyze_sentiment(message_text)
            if "order" in message_text.lower():
                self.current_intent = "order_tracking"
            elif "return" in message_text.lower():
                self.current_intent = "return_request"
            else:
                self.current_intent = "faq"
            bot_response_text = response.content
            if response.tool_calls:
                tool_call = response.tool_calls[0]
                if tool_call.name == "search_faq":
                    result = json.loads(tool_call.result)
                    bot_response_text = result.get("answer", "I am not sure.")
                else:
                    bot_response_text = f"Tool `{tool_call.name}` was called. Result: {tool_call.result}"
        except Exception as e:
            logging.exception(f"Error processing message: {e}")
            if "quota" in str(e).lower():
                bot_response_text = "I am currently experiencing high traffic and cannot respond. Please try again later."
            else:
                bot_response_text = "An error occurred. Please try again."
        self.messages.append(
            {
                "id": str(len(self.messages) + 2),
                "text": bot_response_text,
                "sender": "bot",
                "timestamp": datetime.datetime.utcnow().strftime("%H:%M"),
                "sentiment": "neutral",
            }
        )
        self.is_processing = False
        self.current_message = ""
        yield
        yield

    @rx.event
    def clear_chat(self):
        self.messages = []
        self.on_load()

    @rx.event
    def set_page(self, page_name: str):
        self.current_page = page_name