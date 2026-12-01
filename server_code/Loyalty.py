import anvil.server
import anvil.users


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
