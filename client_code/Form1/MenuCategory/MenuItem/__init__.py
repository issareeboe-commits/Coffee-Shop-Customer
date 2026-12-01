from ._anvil_designer import MenuItemTemplate
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users


class MenuItem(MenuItemTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)

    if "small_price" in self.item:
      self.single_add_button.visible = False
      self.add_small_button.visible = True
      self.add_large_button.visible = True
      self.add_small_button.text = "Add S"
      self.add_large_button.text = "Add L"
    else:
      self.single_add_button.visible = True
      self.add_small_button.visible = False
      self.add_large_button.visible = False
      self.single_add_button.text = "Add +"

  @handle("single_add_button", "click")
  def single_add_button_click(self, **event_args):
    self.parent.raise_event(
      "x-add-to-cart",
      name=self.item["name"],
      size="",
      unit_price=self.item["unit_price"],
    )

  @handle("add_small_button", "click")
  def add_small_button_click(self, **event_args):
    self.parent.raise_event(
      "x-add-to-cart",
      name=self.item["name"],
      size="S",
      unit_price=self.item["small_price"],
    )

  @handle("add_large_button", "click")
  def add_large_button_click(self, **event_args):
    self.parent.raise_event(
      "x-add-to-cart",
      name=self.item["name"],
      size="L",
      unit_price=self.item["large_price"],
    )
