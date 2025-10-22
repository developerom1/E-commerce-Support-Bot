import reflex as rx
from app.states.state import ChatState


def nav_button(text: str, icon: str, page: str) -> rx.Component:
    return rx.el.button(
        rx.icon(icon, class_name="w-5 h-5"),
        rx.el.span(text),
        on_click=lambda: ChatState.set_page(page),
        class_name=rx.cond(
            ChatState.current_page == page,
            "flex items-center w-full text-sm font-semibold gap-3 rounded-lg px-3 py-2 text-white bg-blue-500 transition-all",
            "flex items-center w-full text-sm font-medium gap-3 rounded-lg px-3 py-2 text-gray-500 hover:bg-gray-100 transition-all",
        ),
    )


def sidebar() -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.a(
                rx.icon("bot", class_name="h-8 w-8 text-blue-600"),
                rx.el.span("Support Bot", class_name="text-xl font-bold text-gray-800"),
                class_name="flex items-center gap-2 font-semibold text-lg",
                href="/",
            ),
            class_name="flex items-center border-b h-16 px-6",
        ),
        rx.el.div(
            rx.el.nav(
                nav_button("Chat", "messages-square", "chat"),
                nav_button("Orders", "package", "orders"),
                nav_button("Analytics", "bar-chart-3", "analytics"),
                class_name="grid items-start gap-2 px-4 text-sm font-medium",
            ),
            class_name="flex-1 overflow-auto py-2",
        ),
        class_name="hidden border-r bg-gray-50/40 md:flex md:flex-col w-64",
    )


def message_bubble(message: dict) -> rx.Component:
    return rx.cond(
        message["sender"] == "bot",
        rx.el.div(
            rx.el.div(
                rx.el.p(message["text"], class_name="text-sm text-gray-800"),
                class_name="p-3 rounded-lg bg-gray-100 max-w-xs",
            ),
            rx.el.span(message["timestamp"], class_name="text-xs text-gray-500 mt-1"),
            class_name="flex flex-col items-start mb-4",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(message["text"], class_name="text-sm text-white"),
                class_name="p-3 rounded-lg bg-blue-500 max-w-xs",
            ),
            rx.el.span(
                message["timestamp"],
                class_name="text-xs text-gray-500 mt-1 text-right w-full",
            ),
            class_name="flex flex-col items-end mb-4",
        ),
    )


def chat_area() -> rx.Component:
    return rx.el.div(
        rx.el.header(
            rx.el.h2("Customer Support Bot", class_name="text-lg font-semibold"),
            class_name="flex items-center justify-between p-4 border-b",
        ),
        rx.el.div(
            rx.foreach(ChatState.messages, message_bubble),
            rx.cond(
                ChatState.is_processing,
                rx.el.div(rx.spinner(size="3"), class_name="p-4 flex justify-center"),
                None,
            ),
            class_name="flex-1 overflow-auto p-4",
        ),
        rx.el.div(
            rx.el.form(
                rx.el.input(
                    placeholder="Type your message...",
                    name="current_message",
                    class_name="flex-1 bg-transparent outline-none",
                    key=ChatState.current_message,
                    disabled=ChatState.is_processing,
                ),
                rx.el.button(
                    rx.icon("send", class_name="h-5 w-5"),
                    type_="submit",
                    class_name="rounded-full p-2 hover:bg-gray-100",
                    is_disabled=ChatState.is_processing,
                ),
                on_submit=ChatState.send_message,
                reset_on_submit=True,
                class_name="flex items-center w-full rounded-lg border bg-white px-3 py-1",
            ),
            class_name="p-4 border-t bg-gray-50",
        ),
        class_name="flex flex-col h-full",
    )


def index() -> rx.Component:
    return rx.el.div(
        sidebar(),
        rx.el.main(
            rx.cond(
                ChatState.current_page == "chat",
                chat_area(),
                rx.el.div(
                    rx.el.h1(
                        ChatState.current_page.capitalize(),
                        class_name="text-2xl font-bold",
                    ),
                    rx.el.p(
                        f"Welcome to the {ChatState.current_page} page.",
                        class_name="text-gray-500",
                    ),
                    class_name="p-6",
                ),
            ),
            class_name="flex-1",
        ),
        on_mount=ChatState.on_load,
        class_name="flex min-h-screen w-full font-['Inter'] bg-white",
    )


def status_badge(status: str) -> rx.Component:
    color_map = {
        "Processing": "bg-yellow-100 text-yellow-800",
        "Shipped": "bg-blue-100 text-blue-800",
        "Delivered": "bg-green-100 text-green-800",
        "Cancelled": "bg-red-100 text-red-800",
    }
    return rx.el.span(
        status,
        class_name=f"px-2 py-1 text-xs font-medium rounded-full {color_map.get(status, 'bg-gray-100 text-gray-800')}",
    )


def order_card(order: dict) -> rx.Component:
    return rx.el.div(
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    f"Order #{order['order_number']}",
                    class_name="font-semibold text-gray-800",
                ),
                rx.el.p(order["customer_name"], class_name="text-sm text-gray-600"),
                rx.el.p(order["customer_email"], class_name="text-sm text-gray-500"),
                class_name="flex-1",
            ),
            rx.el.div(
                status_badge(order["status"]),
                rx.el.p(
                    f"${order['total_amount']:.2f}",
                    class_name="font-semibold text-lg text-gray-900",
                ),
                class_name="flex flex-col items-end gap-2",
            ),
            class_name="flex justify-between items-start",
        ),
        class_name="p-4 border rounded-lg bg-white shadow-sm",
    )


def orders_page() -> rx.Component:
    return rx.el.div(
        rx.el.h1("Orders", class_name="text-2xl font-bold mb-6"),
        rx.el.div(
            rx.foreach(ChatState.orders, order_card),
            class_name="grid gap-4 md:grid-cols-2 lg:grid-cols-3",
        ),
        class_name="p-6",
    )


def metric_card(title: str, value: rx.Var, icon: str) -> rx.Component:
    return rx.el.div(
        rx.el.div(rx.icon(icon, class_name="h-6 w-6 text-gray-500"), class_name="mb-2"),
        rx.el.p(title, class_name="text-sm font-medium text-gray-600"),
        rx.el.p(value, class_name="text-3xl font-bold text-gray-900"),
        class_name="p-4 border rounded-lg bg-white shadow-sm",
    )


def analytics_page() -> rx.Component:
    return rx.el.div(
        rx.el.h1("Analytics", class_name="text-2xl font-bold mb-6"),
        rx.el.div(
            metric_card(
                "Total Conversations",
                ChatState.analytics.get("total_conversations", 0),
                "message-circle",
            ),
            metric_card(
                "Avg. Response Time",
                ChatState.analytics.get("avg_response_time", 0).to_string() + "s",
                "clock",
            ),
            metric_card(
                "Satisfaction Score",
                ChatState.analytics.get("satisfaction_score", 0).to_string() + "%",
                "smile",
            ),
            metric_card(
                "Intent Accuracy",
                ChatState.analytics.get("intent_accuracy", 0).to_string() + "%",
                "target",
            ),
            class_name="grid gap-4 md:grid-cols-2 lg:grid-cols-4 mb-6",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.h2(
                    "Intent Distribution", class_name="text-lg font-semibold mb-4"
                ),
                rx.recharts.pie_chart(
                    rx.recharts.pie(
                        data_key="value",
                        data=ChatState.analytics.get("intent_distribution", []),
                        cx="50%",
                        cy="50%",
                        outer_radius=80,
                        fill="#8884d8",
                        label=True,
                        stroke="#fff",
                        stroke_width=2,
                    ),
                    rx.recharts.tooltip(),
                    width="100%",
                    height=300,
                ),
                class_name="p-4 border rounded-lg bg-white shadow-sm",
            ),
            rx.el.div(
                rx.el.h2(
                    "Sentiment Breakdown", class_name="text-lg font-semibold mb-4"
                ),
                rx.recharts.bar_chart(
                    rx.recharts.x_axis(data_key="name"),
                    rx.recharts.y_axis(),
                    rx.recharts.tooltip(),
                    rx.recharts.bar(data_key="value", fill="#82ca9d"),
                    data=ChatState.analytics.get("sentiment_breakdown", []),
                    width="100%",
                    height=300,
                ),
                class_name="p-4 border rounded-lg bg-white shadow-sm",
            ),
            class_name="grid gap-4 md:grid-cols-2",
        ),
        class_name="p-6",
    )


def index() -> rx.Component:
    return rx.el.div(
        sidebar(),
        rx.el.main(
            rx.match(
                ChatState.current_page,
                ("chat", chat_area()),
                ("orders", orders_page()),
                ("analytics", analytics_page()),
                rx.el.div("Select a page", class_name="p-6"),
            ),
            class_name="flex-1",
        ),
        on_mount=ChatState.on_load,
        class_name="flex min-h-screen w-full font-['Inter'] bg-white",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index)