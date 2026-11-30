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
  {
    "name": "BAKERY & SNACKS",
    "items": [
      {"name": "Croissant", "price_text": "฿85", "unit_price": 85},
      {"name": "Chocolate Chip Cookie", "price_text": "฿80", "unit_price": 80},
      {"name": "Blueberry Muffin", "price_text": "฿85", "unit_price": 85},
      {"name": "Avocado Toast", "price_text": "฿100", "unit_price": 100},
      {"name": "Granola Bowl", "price_text": "฿95", "unit_price": 95},
    ],
  },
]


class Form1(Form1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    super().__init__(**properties)
    self.cart = Cart()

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
      return

    cart_panel = RepeatingPanel()
    cart_panel.item_template = "M3_App.Form1.CartItem"
    cart_panel.items = self.cart.display_items
    cart_panel.role = "cart-items"
    self.content_panel.add_component(cart_panel)
    self.content_panel.add_component(
      Label(text="Total: ฿{}".format(self.cart.total), role="cart-total")
    )
