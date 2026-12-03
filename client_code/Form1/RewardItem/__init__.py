from ._anvil_designer import RewardItemTemplate
from anvil import *


class RewardItem(RewardItemTemplate):
  def __init__(self, **properties):
    super().__init__(**properties)
    self.redeem_button.enabled = self.item["can_redeem"]

  @handle("redeem_button", "click")
  def redeem_button_click(self, **event_args):
    self.parent.raise_event(
      "x-redeem-reward", reward_id=self.item["id"]
    )
