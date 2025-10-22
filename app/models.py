from typing import TypedDict, Optional
import datetime


class Product(TypedDict):
    id: Optional[int]
    name: str
    description: str
    price: float
    stock: int
    category: str


class Order(TypedDict):
    id: Optional[int]
    order_number: str
    customer_name: str
    customer_email: str
    status: str
    total_amount: float
    created_at: datetime.datetime


class OrderItem(TypedDict):
    id: Optional[int]
    order_id: int
    product_id: int
    quantity: int
    price: float


class SupportTicket(TypedDict):
    id: Optional[int]
    ticket_number: str
    customer_email: str
    subject: str
    status: str
    priority: str
    created_at: datetime.datetime
    resolved_at: Optional[datetime.datetime]


class Conversation(TypedDict):
    id: Optional[int]
    ticket_id: Optional[int]
    message: str
    sender: str
    timestamp: datetime.datetime
    sentiment: Optional[str]