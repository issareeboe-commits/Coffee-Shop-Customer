import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
class Cart:
  def __init__(self):
    self._items = []

  def add(self, name, size, unit_price):
    for item in self._items:
      if item["name"] == name and item["size"] == size:
        item["quantity"] += 1
        return

    self._items.append({
      "name": name,
      "size": size,
      "unit_price": unit_price,
      "quantity": 1,
    })

  def clear(self):
    self._items = []

  @property
  def item_count(self):
    return sum(item["quantity"] for item in self._items)

  @property
  def total(self):
    return sum(item["unit_price"] * item["quantity"] for item in self._items)

  @property
  def display_items(self):
    display_items = []
    for item in self._items:
      size = " ({})".format(item["size"]) if item["size"] else ""
      display_items.append({
        "description": "{}{} × {}".format(
          item["name"], size, item["quantity"]
        ),
        "line_total": "฿{}".format(item["unit_price"] * item["quantity"]),
      })
    return display_items
