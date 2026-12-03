from ._anvil_designer import CartPageTemplate
from anvil import *


class CartPage(CartPageTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.cart_items_panel.items = []
    self.empty_message.visible = True
    self.cart_items_panel.visible = False
    self.cart_total_label.visible = False
    self.checkout_button.visible = False

  def set_cart(self, cart):
    items = cart.display_items
    has_items = bool(items)
    self.empty_message.visible = not has_items
    self.cart_items_panel.visible = has_items
    self.cart_total_label.visible = has_items
    self.checkout_button.visible = has_items
    self.cart_items_panel.items = items
    if has_items:
      self.cart_total_label.text = "Total: ฿{}".format(cart.total)

  @handle("checkout_button", "click")
  def checkout_button_click(self, **event_args):
    self.raise_event("x-checkout")

  @handle("back_button", "click")
  def back_button_click(self, **event_args):
    self.raise_event("x-back-to-menu")
