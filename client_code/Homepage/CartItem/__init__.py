from ._anvil_designer import CartItemTemplate
from anvil import *


class CartItem(CartItemTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
