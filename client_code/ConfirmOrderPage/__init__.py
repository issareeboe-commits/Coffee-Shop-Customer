from ._anvil_designer import ConfirmOrderPageTemplate
from anvil import *


PICKUP_TIME_OPTIONS = [
  "Pick Up Now",
  "30 minutes later",
  "1 hour later",
  "Other",
]


class ConfirmOrderPage(ConfirmOrderPageTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.payment_items_panel.items = []
    self.pickup_time_dropdown.items = PICKUP_TIME_OPTIONS
    self.pickup_time_dropdown.selected_value = PICKUP_TIME_OPTIONS[0]
    self.payment_items = []
    self.set_order([], 0, PICKUP_TIME_OPTIONS[0], "")

  def set_order(self, items, total, pickup_time_choice, custom_pickup_time):
    self.payment_items = items
    has_order = bool(items)
    self.empty_message.visible = not has_order
    self.payment_items_panel.visible = has_order
    self.payment_total_label.visible = has_order
    self.schedule_pickup_label.visible = has_order
    self.pickup_time_dropdown.visible = has_order
    self.confirm_button.visible = has_order
    self.payment_items_panel.items = items
    if has_order:
      self.payment_total_label.text = "Total bill: ฿{}".format(total)

    self.pickup_time_dropdown.selected_value = pickup_time_choice
    self.pickup_time_input.text = custom_pickup_time
    self.pickup_time_input.visible = (
      has_order and pickup_time_choice == "Other"
    )

  @handle("pickup_time_dropdown", "change")
  def pickup_time_dropdown_change(self, **event_args):
    choice = (
      self.pickup_time_dropdown.selected_value or PICKUP_TIME_OPTIONS[0]
    )
    self.pickup_time_input.visible = choice == "Other"
    self.raise_event(
      "x-pickup-time-changed",
      choice=choice,
      custom_time=self.pickup_time_input.text.strip(),
    )

  @handle("pickup_time_input", "change")
  def pickup_time_input_change(self, **event_args):
    self.raise_event(
      "x-pickup-time-changed",
      choice=self.pickup_time_dropdown.selected_value or PICKUP_TIME_OPTIONS[0],
      custom_time=self.pickup_time_input.text.strip(),
    )

  @handle("confirm_button", "click")
  def confirm_button_click(self, **event_args):
    if not self.payment_items:
      return

    selected_pickup_time = (
      self.pickup_time_dropdown.selected_value or PICKUP_TIME_OPTIONS[0]
    )
    if selected_pickup_time == "Other":
      selected_pickup_time = self.pickup_time_input.text.strip()
      if not selected_pickup_time:
        Notification(
          "Please enter your pickup time.",
          timeout=2.5,
          role="pickup-time-required",
        ).show()
        return

    self.raise_event("x-confirm-order", pickup_time=selected_pickup_time)

  @handle("back_button", "click")
  def back_button_click(self, **event_args):
    self.raise_event("x-back-to-menu")
