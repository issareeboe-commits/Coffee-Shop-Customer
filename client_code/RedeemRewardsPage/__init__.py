from ._anvil_designer import RedeemRewardsPageTemplate
from anvil import *
import anvil.server
import anvil.users
from ..RewardCatalog import (
  REWARD_COSTS,
  REWARD_IDS,
  REWARD_IMAGES,
  REWARD_NAMES,
)


class RedeemRewardsPage(RedeemRewardsPageTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.loyalty_points = 0
    self.rewards_panel.items = []
    self.refresh_rewards()

  def refresh_rewards(self, total_points=None):
    is_logged_in = anvil.users.get_user() is not None
    if is_logged_in:
      if total_points is None:
        total_points = anvil.server.call("get_loyalty_points")
      self.loyalty_points = total_points
      self.points_label.text = "Your points: {}".format(self.loyalty_points)
      self.points_label.visible = True
      self.instruction_label.text = (
        "Choose a Daymade reward to redeem with your points."
      )
      self.login_button.visible = False
    else:
      self.loyalty_points = 0
      self.points_label.visible = False
      self.instruction_label.text = (
        "Log in or sign up to see your points and redeem rewards."
      )
      self.login_button.visible = True

    reward_items = []
    for reward_id in REWARD_IDS:
      points_cost = REWARD_COSTS[reward_id]
      can_redeem = is_logged_in and self.loyalty_points >= points_cost
      if not is_logged_in:
        status_text = "Log in to redeem"
      elif can_redeem:
        status_text = "Ready to redeem"
      else:
        status_text = "{} more points needed".format(
          points_cost - self.loyalty_points
        )
      reward_items.append({
        "id": reward_id,
        "name": REWARD_NAMES[reward_id],
        "points": points_cost,
        "image": REWARD_IMAGES[reward_id],
        "can_redeem": can_redeem,
        "status_text": status_text,
      })
    self.rewards_panel.items = reward_items

  @handle("login_button", "click")
  def login_button_click(self, **event_args):
    user = anvil.users.login_with_form(
      show_signup_option=True,
      allow_cancel=True,
    )
    if user is not None:
      self.refresh_rewards()
      self.raise_event(
        "x-points-updated", total_points=self.loyalty_points
      )

  @handle("rewards_panel", "x-redeem-reward")
  def rewards_panel_redeem_reward(self, reward_id, **event_args):
    if anvil.users.get_user() is None:
      Notification("Log in to redeem a reward.", timeout=2.5).show()
      return

    result = anvil.server.call("redeem_reward", reward_id)
    Notification(result["message"], timeout=2.5).show()
    self.refresh_rewards(total_points=result["total_points"])
    self.raise_event(
      "x-points-updated", total_points=self.loyalty_points
    )
