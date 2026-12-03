from ._anvil_designer import OrderStatusPageTemplate
from anvil import *


ORDER_STATUS_STEPS = [
  "Order received",
  "Preparing your order",
  "Ready for pickup",
  "Completed",
]
LOYALTY_POINTS_PER_CUP = 5


class OrderStatusPage(OrderStatusPageTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.order_items_panel.items = []
    self.set_order([], 0, "", 0, 0, 0, False)

  def set_order(
    self,
    items,
    total,
    pickup_time,
    status_index,
    points_earned,
    total_points,
    is_member,
  ):
    has_order = bool(items)
    self.empty_message.visible = not has_order
    self.confirmation_message.visible = has_order
    self.pickup_time_message.visible = has_order
    self.status_steps_message.visible = has_order
    self.order_items_panel.visible = has_order
    self.order_total_label.visible = has_order
    self.points_label.visible = has_order
    if not has_order:
      return

    self.pickup_time_message.text = "Pickup time: {}".format(pickup_time)
    status_lines = []
    for index, status in enumerate(ORDER_STATUS_STEPS):
      marker = "●" if index == status_index else "○"
      current = " — Current" if index == status_index else ""
      status_lines.append("{} {}{}".format(marker, status, current))
    self.status_steps_message.text = "\n".join(status_lines)
    self.order_items_panel.items = items
    self.order_total_label.text = "Order total: ฿{}".format(total)
    if is_member:
      points_text = "Loyalty points earned: {} | Total points: {}".format(
        points_earned, total_points
      )
    else:
      points_text = "Sign in before your next order to earn {} points per cup.".format(
        LOYALTY_POINTS_PER_CUP
      )
    self.points_label.text = points_text
