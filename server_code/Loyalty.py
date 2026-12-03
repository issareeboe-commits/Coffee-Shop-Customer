from datetime import datetime, timezone

import anvil.server
import anvil.tables
import anvil.users
from anvil.tables import app_tables
from M3_App.RewardCatalog import REWARD_COSTS, REWARD_NAMES


POINTS_PER_CUP = 5


def _read_loyalty_points(user) -> int:
  points = user["loyalty_points"]
  if points is None:
    points = 0
    user.update(loyalty_points=points)
  return int(points)


@anvil.server.callable(require_user=True)
def get_loyalty_points() -> int:
  user = anvil.users.get_user()
  assert user is not None
  return _read_loyalty_points(user)


@anvil.server.callable(require_user=True)
@anvil.tables.in_transaction
def award_loyalty_points(cup_count: int) -> dict[str, bool | int | str]:
  if type(cup_count) is not int or cup_count < 1:
    user = anvil.users.get_user()
    assert user is not None
    return {
      "ok": False,
      "message": "Your order could not earn loyalty points.",
      "points_earned": 0,
      "total_points": _read_loyalty_points(user),
    }

  user = anvil.users.get_user()
  assert user is not None
  current_points = _read_loyalty_points(user)
  points_earned = cup_count * POINTS_PER_CUP
  total_points = current_points + points_earned
  user.update(loyalty_points=total_points)
  return {
    "ok": True,
    "points_earned": points_earned,
    "total_points": total_points,
  }


@anvil.server.callable(require_user=True)
@anvil.tables.in_transaction
def redeem_reward(reward_id: str) -> dict[str, bool | int | str]:
  user = anvil.users.get_user()
  assert user is not None
  current_points = _read_loyalty_points(user)

  if type(reward_id) is not str or reward_id not in REWARD_COSTS:
    return {
      "ok": False,
      "message": "That reward is unavailable.",
      "total_points": current_points,
    }

  points_cost = REWARD_COSTS[reward_id]
  if current_points < points_cost:
    return {
      "ok": False,
      "message": "You need {} points to redeem this reward.".format(
        points_cost
      ),
      "total_points": current_points,
    }

  total_points = current_points - points_cost
  user.update(loyalty_points=total_points)
  reward_name = REWARD_NAMES[reward_id]
  app_tables.reward_redemptions.add_row(
    user=user,
    reward_id=reward_id,
    reward_name=reward_name,
    points_spent=points_cost,
    redeemed_at=datetime.now(timezone.utc),
    status="pending",
  )
  return {
    "ok": True,
    "message": "{} redeemed for {} points. {} points remain.".format(
      reward_name, points_cost, total_points
    ),
    "points_spent": points_cost,
    "total_points": total_points,
  }
