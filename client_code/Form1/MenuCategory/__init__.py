from ._anvil_designer import MenuCategoryTemplate
from anvil import *


class MenuCategory(MenuCategoryTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.items_panel.items = self.item["items"]

  @handle("items_panel", "x-add-to-cart")
  def items_panel_add_to_cart(self, name, size, unit_price, **event_args):
    self.parent.raise_event(
      "x-add-to-cart", name=name, size=size, unit_price=unit_price
    )
