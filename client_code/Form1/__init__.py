from ._anvil_designer import Form1Template
from anvil import *
import anvil.server
import anvil.users
from ..Cart import Cart
from ..CartPage import CartPage
from ..ConfirmOrderPage import ConfirmOrderPage, PICKUP_TIME_OPTIONS
from ..Menu import Menu
from ..OrderStatusPage import OrderStatusPage
from ..RedeemRewardsPage import RedeemRewardsPage


class Form1(Form1Template):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.cart = Cart()
    self.payment_items = []
    self.payment_total = 0
    self.payment_item_count = 0
    self.order_items = []
    self.order_total = 0
    self.order_points_earned = 0
    self.order_status_index = 0
    self.loyalty_points = 0
    self.pickup_time_choice = PICKUP_TIME_OPTIONS[0]
    self.custom_pickup_time = ""
    self.order_pickup_time = ""
    self.refresh_membership_status()

  def refresh_membership_status(self):
    if anvil.users.get_user() is None:
      self.loyalty_points = 0
      self.membership_login_button.text = "Log In for membership"
      return

    self.loyalty_points = anvil.server.call("get_loyalty_points")
    self.membership_login_button.text = "Member: {} pts".format(
      self.loyalty_points
    )

  def show_page(self, page):
    self.content_panel.clear()
    self.content_panel.add_component(page)

  @handle("membership_login_button", "click")
  def membership_login_button_click(self, **event_args):
    if anvil.users.get_user() is None:
      user = anvil.users.login_with_form(
        show_signup_option=True,
        allow_cancel=True,
      )
      if user is None:
        return

      self.refresh_membership_status()
      Notification(
        "Membership is ready. You have {} points.".format(
          self.loyalty_points
        ),
        timeout=2.5,
      ).show()
      return

    self.refresh_membership_status()
    Notification(
      "You have {} loyalty points.".format(self.loyalty_points),
      timeout=2.5,
    ).show()

  @handle("menu_button", "click")
  def menu_button_click(self, **event_args):
    menu_page = Menu()
    menu_page.add_event_handler("x-add-to-cart", self.menu_item_added)
    self.show_page(menu_page)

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
    cart_page = CartPage()
    cart_page.set_cart(self.cart)
    cart_page.add_event_handler("x-checkout", self.confirm_order_click)
    cart_page.add_event_handler("x-back-to-menu", self.menu_button_click)
    self.show_page(cart_page)

  def confirm_order_click(self, **event_args):
    if not self.cart.display_items:
      return

    self.payment_items = self.cart.display_items
    self.payment_total = self.cart.total
    self.payment_item_count = self.cart.item_count
    self.cart.clear()
    self.cart_button.text = "Cart (0)"
    self.show_payment()

  @handle("payment_button", "click")
  def payment_button_click(self, **event_args):
    self.show_payment()

  def show_payment(self):
    page = ConfirmOrderPage()
    page.set_order(
      self.payment_items,
      self.payment_total,
      self.pickup_time_choice,
      self.custom_pickup_time,
    )
    page.add_event_handler(
      "x-confirm-order", self.payment_confirm_order_click
    )
    page.add_event_handler(
      "x-pickup-time-changed", self.pickup_time_changed
    )
    page.add_event_handler("x-back-to-menu", self.menu_button_click)
    self.show_page(page)

  def pickup_time_changed(self, choice, custom_time, **event_args):
    self.pickup_time_choice = choice
    self.custom_pickup_time = custom_time

  def payment_confirm_order_click(self, pickup_time, **event_args):
    if not self.payment_items:
      return

    self.order_pickup_time = pickup_time
    self.order_items = self.payment_items
    self.order_total = self.payment_total
    if anvil.users.get_user() is not None:
      point_result = anvil.server.call(
        "award_loyalty_points", self.payment_item_count
      )
      if not point_result["ok"]:
        Notification(point_result["message"], timeout=2.5).show()
        return
      self.order_points_earned = point_result["points_earned"]
      self.loyalty_points = point_result["total_points"]
    else:
      self.order_points_earned = 0
      self.loyalty_points = 0

    self.order_status_index = 0
    self.payment_items = []
    self.payment_total = 0
    self.payment_item_count = 0
    self.pickup_time_choice = PICKUP_TIME_OPTIONS[0]
    self.custom_pickup_time = ""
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
    page = OrderStatusPage()
    page.set_order(
      self.order_items,
      self.order_total,
      self.order_pickup_time,
      self.order_status_index,
      self.order_points_earned,
      self.loyalty_points,
      anvil.users.get_user() is not None,
    )
    self.show_page(page)

  @handle("rewards_button", "click")
  def rewards_button_click(self, **event_args):
    rewards_page = RedeemRewardsPage()
    rewards_page.add_event_handler(
      "x-points-updated", self.reward_points_updated
    )
    if anvil.users.get_user() is None:
      self.membership_login_button.text = "Log In for membership"
    else:
      self.loyalty_points = rewards_page.loyalty_points
      self.membership_login_button.text = "Member: {} pts".format(
        self.loyalty_points
      )
    self.show_page(rewards_page)

  def reward_points_updated(self, total_points, **event_args):
    self.loyalty_points = total_points
    self.membership_login_button.text = "Member: {} pts".format(
      self.loyalty_points
    )
