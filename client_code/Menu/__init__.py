from ._anvil_designer import MenuTemplate
from anvil import *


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


class Menu(MenuTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.categories_panel.items = MENU_CATEGORIES

  @handle("categories_panel", "x-add-to-cart")
  def categories_panel_add_to_cart(
    self, name, size, unit_price, **event_args
  ):
    self.raise_event(
      "x-add-to-cart", name=name, size=size, unit_price=unit_price
    )
