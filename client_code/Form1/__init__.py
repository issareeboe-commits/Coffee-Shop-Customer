from ._anvil_designer import Form1Template
from anvil import *
import anvil.google.auth, anvil.google.drive
from anvil.google.drive import app_files
import anvil.server
import anvil.tables as tables
import anvil.tables.query as q
from anvil.tables import app_tables
import anvil.users
from ..Cart import Cart
from ..RewardCatalog import (
  REWARD_COSTS,
  REWARD_IDS,
  REWARD_IMAGES,
  REWARD_NAMES,
)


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

ORDER_STATUS_STEPS = [
  "Order received",
  "Preparing your order",
  "Ready for pickup",
  "Completed",
]
LOYALTY_POINTS_PER_CUP = 5
PICKUP_TIME_OPTIONS = [
  "Pick Up Now",
  "30 minutes later",
  "1 hour later",
  "Other",
]


class Form1(Form1Template):
  def __init__(self, **properties):
    # Set Form properties and Data Bindings.
    super().__init__(**properties)
    self.cart = Cart()
    self.payment_items = []
    self.payment_total = 0
    self.payment_item_count = 0
    self.order_items = []
    self.order_total = 0
    self.order_points_earned = 0
    self.loyalty_points = 0
    self.pickup_time_choice = PICKUP_TIME_OPTIONS[0]
    self.custom_pickup_time = ""
    self.order_pickup_time = ""
    self.refresh_membership_status()

    # Any code you write here will run before the form opens.

  def refresh_membership_status(self):
    user = anvil.users.get_user()
    if user is None:
      self.loyalty_points = 0
      self.membership_login_button.text = "Log In for membership"
      return

    self.loyalty_points = anvil.server.call("get_loyalty_points")
    self.membership_login_button.text = "Member: {} pts".format(
      self.loyalty_points
    )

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
    selected_item = "{} ({})".format(name, size) if size else name
    Notification(
      "{} added to cart!".format(selected_item),
      timeout=2.5,
      role="cart-added",
    ).show()

  @handle("rewards_button", "click")
  def rewards_button_click(self, **event_args):
    self.show_rewards()

  def show_rewards(self):
    self.refresh_membership_status()
    is_logged_in = anvil.users.get_user() is not None
    self.content_panel.clear()
    rewards_banner = Image(source="_/theme/RewardCatalog.JPG")
    rewards_banner.role = "rewards-banner"
    self.content_panel.add_component(rewards_banner)
    self.content_panel.add_component(
      Label(text="REDEEM REWARDS", role="menu-page-title")
    )

    if is_logged_in:
      self.content_panel.add_component(
        Label(
          text="Your points: {}".format(self.loyalty_points),
          role="loyalty-points",
        )
      )
      self.content_panel.add_component(
        Label(
          text="Choose a Daymade reward to redeem with your points.",
          role="payment-instruction",
        )
      )
    else:
      self.content_panel.add_component(
        Label(
          text="Log in or sign up to see your points and redeem rewards.",
          role="payment-instruction",
        )
      )
      login_button = Button(text="Log In or Sign Up")
      login_button.role = "cart-action-button"
      login_button.add_event_handler("click", self.rewards_login_button_click)
      self.content_panel.add_component(login_button)

    reward_items = []
    for reward_id in REWARD_IDS:
      points_cost = REWARD_COSTS[reward_id]
      can_redeem = is_logged_in and self.loyalty_points >= points_cost
      if not is_logged_in:
        status_text = "Log in to redeem"
      elif can_redeem:
        status_text = "Ready to redeem"
      else:
        points_needed = points_cost - self.loyalty_points
        status_text = "{} more points needed".format(points_needed)
      reward_items.append({
        "id": reward_id,
        "name": REWARD_NAMES[reward_id],
        "points": points_cost,
        "image": REWARD_IMAGES[reward_id],
        "can_redeem": can_redeem,
        "status_text": status_text,
      })

    rewards_panel = RepeatingPanel()
    rewards_panel.item_template = "M3_App.Form1.RewardItem"
    rewards_panel.items = reward_items
    rewards_panel.role = "reward-grid"
    rewards_panel.add_event_handler(
      "x-redeem-reward", self.reward_redeem_requested
    )
    self.content_panel.add_component(rewards_panel)

  def rewards_login_button_click(self, **event_args):
    user = anvil.users.login_with_form(
      show_signup_option=True,
      allow_cancel=True,
    )
    if user is not None:
      self.show_rewards()

  def reward_redeem_requested(self, reward_id, **event_args):
    if anvil.users.get_user() is None:
      Notification("Log in to redeem a reward.", timeout=2.5).show()
      return

    result = anvil.server.call("redeem_reward", reward_id)
    self.loyalty_points = result["total_points"]
    if result["ok"]:
      self.membership_login_button.text = "Member: {} pts".format(
        self.loyalty_points
      )
    Notification(result["message"], timeout=2.5).show()
    self.show_rewards()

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
      self.add_cart_action_buttons(include_confirm=False)
      return

    cart_panel = RepeatingPanel()
    cart_panel.item_template = "M3_App.Form1.CartItem"
    cart_panel.items = self.cart.display_items
    cart_panel.role = "cart-items"
    self.content_panel.add_component(cart_panel)
    self.content_panel.add_component(
      Label(text="Total: ฿{}".format(self.cart.total), role="cart-total")
    )
    self.add_cart_action_buttons(include_confirm=True)

  def add_cart_action_buttons(self, include_confirm):
    if include_confirm:
      confirm_button = Button(text="Checkout")
      confirm_button.role = "cart-confirm-button"
      confirm_button.add_event_handler("click", self.confirm_order_click)
      self.content_panel.add_component(confirm_button)

    back_button = Button(text="Back to Menu")
    back_button.role = "cart-action-button"
    back_button.add_event_handler("click", self.menu_button_click)
    self.content_panel.add_component(back_button)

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
    self.content_panel.clear()
    self.content_panel.add_component(
      Label(text="PAYMENT SUMMARY", role="menu-page-title")
    )
    self.content_panel.add_component(
      Label(
        text="Please Check your Order before confirming",
        role="payment-instruction",
      )
    )

    if not self.payment_items:
      self.content_panel.add_component(
        Label(text="There is no order waiting for confirmation.", role="cart-empty-message")
      )
      return

    payment_panel = RepeatingPanel()
    payment_panel.item_template = "M3_App.Form1.CartItem"
    payment_panel.items = self.payment_items
    payment_panel.role = "cart-items"
    self.content_panel.add_component(payment_panel)
    self.content_panel.add_component(
      Label(text="Total bill: ฿{}".format(self.payment_total), role="cart-total")
    )
    self.content_panel.add_component(
      Label(text="Schedule Pickup", role="payment-instruction")
    )
    self.pickup_time_dropdown = DropDown(
      items=PICKUP_TIME_OPTIONS,
      selected_value=self.pickup_time_choice,
    )
    self.pickup_time_dropdown.add_event_handler(
      "change", self.pickup_time_changed
    )
    self.content_panel.add_component(self.pickup_time_dropdown)
    self.pickup_time_input = TextBox(
      text=self.custom_pickup_time,
      placeholder="Enter your pickup time",
      visible=self.pickup_time_choice == "Other",
    )
    self.pickup_time_input.add_event_handler(
      "change", self.pickup_time_input_changed
    )
    self.content_panel.add_component(self.pickup_time_input)
    confirm_button = Button(text="Confirm Order")
    confirm_button.role = "cart-confirm-button"
    confirm_button.add_event_handler(
      "click", self.payment_confirm_order_click
    )
    self.content_panel.add_component(confirm_button)

    back_button = Button(text="Back to Home")
    back_button.role = "cart-action-button"
    back_button.add_event_handler("click", self.menu_button_click)
    self.content_panel.add_component(back_button)

  def pickup_time_changed(self, **event_args):
    self.pickup_time_choice = (
      self.pickup_time_dropdown.selected_value or PICKUP_TIME_OPTIONS[0]
    )
    self.pickup_time_input.visible = self.pickup_time_choice == "Other"

  def pickup_time_input_changed(self, **event_args):
    self.custom_pickup_time = self.pickup_time_input.text.strip()

  def payment_confirm_order_click(self, **event_args):
    if not self.payment_items:
      return

    selected_pickup_time = (
      self.pickup_time_dropdown.selected_value or PICKUP_TIME_OPTIONS[0]
    )
    if selected_pickup_time == "Other":
      custom_pickup_time = self.pickup_time_input.text.strip()
      if not custom_pickup_time:
        Notification(
          "Please enter your pickup time.",
          timeout=2.5,
          role="pickup-time-required",
        ).show()
        return
      self.order_pickup_time = custom_pickup_time
    else:
      self.order_pickup_time = selected_pickup_time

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
    self.content_panel.clear()
    self.content_panel.add_component(
      Label(text="ORDER STATUS", role="menu-page-title")
    )

    if not self.order_items:
      self.content_panel.add_component(
        Label(text="No confirmed order yet.", role="cart-empty-message")
      )
      return

    self.content_panel.add_component(
      Label(text="Your order has been confirmed.", role="order-status-message")
    )
    self.content_panel.add_component(
      Label(
        text="Pickup time: {}".format(self.order_pickup_time),
        role="order-status-message",
      )
    )
    status_lines = []
    for index, status in enumerate(ORDER_STATUS_STEPS):
      marker = "●" if index == self.order_status_index else "○"
      current = " — Current" if index == self.order_status_index else ""
      status_lines.append("{} {}{}".format(marker, status, current))
    self.content_panel.add_component(
      Label(text="\n".join(status_lines), role="order-status-steps")
    )
    order_panel = RepeatingPanel()
    order_panel.item_template = "M3_App.Form1.CartItem"
    order_panel.items = self.order_items
    order_panel.role = "cart-items"
    self.content_panel.add_component(order_panel)
    self.content_panel.add_component(
      Label(text="Order total: ฿{}".format(self.order_total), role="cart-total")
    )
    if anvil.users.get_user() is not None:
      points_text = "Loyalty points earned: {} | Total points: {}".format(
        self.order_points_earned, self.loyalty_points
      )
    else:
      points_text = "Sign in before your next order to earn {} points per cup.".format(
        LOYALTY_POINTS_PER_CUP
      )
    self.content_panel.add_component(
      Label(text=points_text, role="loyalty-points")
    )
