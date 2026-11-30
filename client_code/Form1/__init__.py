from ._anvil_designer import Form1Template
from anvil import *
from ..Cart import Cart


MENU_CATEGORIES = [
  {
    "name": "CLASSIC COFFEES",
    "items": [
      {"name": "Espresso", "price_text": "S ฿80 / L ฿90", "small_price": 80, "large_price": 90},
      {"name": "Americano", "price_text": "S ฿80 / L ฿90", "small_price": 80, "large_price": 90},
      {"name": "Latte", "price_text": "S ฿85 / L ฿95", "small_price": 85, "large_price": 95},
      {"name": "Cappuccino", "price_text": "S ฿85 / L ฿95", "small_price": 85, "large_price": 95},
      {"name": "Flat White", "price_text": "฿90", "unit_price": 90},
      {"name": "Mocha", "price_text": "S ฿90 / L ฿100", "small_price": 90, "large_price": 100},
    ],
  },
  {
    "name": "SPECIALTY DRINKS",
    "items": [
      {"name": "Vanilla Latte", "price_text": "S ฿90 / L ฿100", "small_price": 90, "large_price": 100},
      {"name": "Caramel Macchiato", "price_text": "S ฿90 / L ฿100", "small_price": 90, "large_price": 100},
      {"name": "Hazelnut Mocha", "price_text": "S ฿90 / L ฿100", "small_price": 90, "large_price": 100},
      {"name": "Lavender Honey Latte", "price_text": "S ฿90 / L ฿100", "small_price": 90, "large_price": 100},
      {"name": "Chai Latte", "price_text": "S ฿85 / L ฿95", "small_price": 85, "large_price": 95},
    ],
  },
  {
    "name": "ICED",
    "items": [
      {"name": "Cold Brew", "price_text": "฿95", "unit_price": 95},
      {"name": "Iced Latte", "price_text": "฿90", "unit_price": 90},
      {"name": "Iced Mocha", "price_text": "฿95", "unit_price": 95},
      {"name": "Iced Matcha Latte", "price_text": "฿100", "unit_price": 100},
      {"name": "Iced Tea (Lemon/Peach)", "price_text": "฿80", "unit_price": 80},
      {"name": "Lemonade", "price_text": "฿80", "unit_price": 80},
    ],
  },
]

ORDER_STATUS_STEPS = [
  "Order received",
  "Preparing your order",
  "Ready for pickup",
  "Completed",
]


class Form1(Form1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    super().__init__(**properties)
    self.cart = Cart()
    self.payment_items = []
    self.payment_total = 0
    self.order_items = []
    self.order_total = 0

    # Any code you write here will run before the form opens.

  @handle("menu_button", "click")
  def menu_button_click(self, **event_args):
    self.content_panel.clear()
    self.content_panel.add_component(
      Label(text="DAYMADE MENU", role="menu-page-title")
    )

    categories_panel = RepeatingPanel()
    categories_panel.item_template = "M3_App.Form1.MenuCategory"
    categories_panel.items = MENU_CATEGORIES
    categories_panel.role = "menu-category-grid"
    categories_panel.add_event_handler("x-add-to-cart", self.menu_item_added)
    self.content_panel.add_component(categories_panel)

  def menu_item_added(self, name, size, unit_price, **event_args):
    self.cart.add(name, size, unit_price)
    self.cart_button.text = "Cart ({})".format(self.cart.item_count)
    selected_item = "{} ({})".format(name, size) if size else name
    Notification(
      "{} added to cart!".format(selected_item),
      timeout=2.5,
      role="cart-added",
    ).show()

  @handle("cart_button", "click")
  def cart_button_click(self, **event_args):
    self.content_panel.clear()
    self.content_panel.add_component(
      Label(text="YOUR CART", role="menu-page-title")
    )

    if not self.cart.display_items:
      self.content_panel.add_component(
        Label(text="Your cart is empty.", role="cart-empty-message")
      )
      self.add_cart_action_buttons(include_confirm=False)
      return

    cart_panel = RepeatingPanel()
    cart_panel.item_template = "M3_App.Form1.CartItem"
    cart_panel.items = self.cart.display_items
    cart_panel.role = "cart-items"
    self.content_panel.add_component(cart_panel)
    self.content_panel.add_component(
      Label(text="Total: ฿{}".format(self.cart.total), role="cart-total")
    )
    self.add_cart_action_buttons(include_confirm=True)

  def add_cart_action_buttons(self, include_confirm):
    if include_confirm:
      confirm_button = Button(text="Checkout")
      confirm_button.role = "cart-confirm-button"
      confirm_button.add_event_handler("click", self.confirm_order_click)
      self.content_panel.add_component(confirm_button)

    back_button = Button(text="Back to Menu")
    back_button.role = "cart-action-button"
    back_button.add_event_handler("click", self.menu_button_click)
    self.content_panel.add_component(back_button)

  def confirm_order_click(self, **event_args):
    if not self.cart.display_items:
      return

    self.payment_items = self.cart.display_items
    self.payment_total = self.cart.total
    self.cart.clear()
    self.cart_button.text = "Cart (0)"
    self.show_payment()

  @handle("payment_button", "click")
  def payment_button_click(self, **event_args):
    self.show_payment()

  def show_payment(self):
    self.content_panel.clear()
    self.content_panel.add_component(
      Label(text="PAYMENT SUMMARY", role="menu-page-title")
    )
    self.content_panel.add_component(
      Label(
        text="Please Check your Order before confirming",
        role="payment-instruction",
      )
    )

    if not self.payment_items:
      self.content_panel.add_component(
        Label(text="There is no order waiting for confirmation.", role="cart-empty-message")
      )
      return

    payment_panel = RepeatingPanel()
    payment_panel.item_template = "M3_App.Form1.CartItem"
    payment_panel.items = self.payment_items
    payment_panel.role = "cart-items"
    self.content_panel.add_component(payment_panel)
    self.content_panel.add_component(
      Label(text="Total bill: ฿{}".format(self.payment_total), role="cart-total")
    )
    confirm_button = Button(text="Confirm Order")
    confirm_button.role = "cart-confirm-button"
    confirm_button.add_event_handler(
      "click", self.payment_confirm_order_click
    )
    self.content_panel.add_component(confirm_button)

    back_button = Button(text="Back to Home")
    back_button.role = "cart-action-button"
    back_button.add_event_handler("click", self.menu_button_click)
    self.content_panel.add_component(back_button)

  def payment_confirm_order_click(self, **event_args):
    if not self.payment_items:
      return

    self.order_items = self.payment_items
    self.order_total = self.payment_total
    self.order_status_index = 0
    self.payment_items = []
    self.payment_total = 0
    Notification(
      "Your order has been confirmed!",
      timeout=2.5,
      role="order-confirmed",
    ).show()
    self.show_order_status()

  @handle("order_status_button", "click")
  def order_status_button_click(self, **event_args):
    self.show_order_status()

  def show_order_status(self):
    self.content_panel.clear()
    self.content_panel.add_component(
      Label(text="ORDER STATUS", role="menu-page-title")
    )

    if not self.order_items:
      self.content_panel.add_component(
        Label(text="No confirmed order yet.", role="cart-empty-message")
      )
      return

    self.content_panel.add_component(
      Label(text="Your order has been confirmed.", role="order-status-message")
    )
    status_lines = []
    for index, status in enumerate(ORDER_STATUS_STEPS):
      marker = "●" if index == self.order_status_index else "○"
      current = " — Current" if index == self.order_status_index else ""
      status_lines.append("{} {}{}".format(marker, status, current))
    self.content_panel.add_component(
      Label(text="\n".join(status_lines), role="order-status-steps")
    )
    order_panel = RepeatingPanel()
    order_panel.item_template = "M3_App.Form1.CartItem"
    order_panel.items = self.order_items
    order_panel.role = "cart-items"
    self.content_panel.add_component(order_panel)
    self.content_panel.add_component(
      Label(text="Order total: ฿{}".format(self.order_total), role="cart-total")
    )
