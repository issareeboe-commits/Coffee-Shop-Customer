import anvil.server
import anvil.users


LOYALTY_POINTS_PER_CUP = 5


@anvil.server.callable(require_user=True)
def get_loyalty_points() -> int:
  user = anvil.users.get_user()
  if user is None:
    raise anvil.server.PermissionDenied("Please log in for membership points.")
  return int(user["loyalty_points"] or 0)


@anvil.server.callable(require_user=True)
def award_loyalty_points(cup_count: int) -> dict[str, int | str | bool]:
  user = anvil.users.get_user()
  if user is None:
    raise anvil.server.PermissionDenied("Please log in for membership points.")
  return _award_points_to_user(user, cup_count)


def _award_points_to_user(user, cup_count: int) -> dict[str, int | str | bool]:
  if type(cup_count) is not int or cup_count <= 0:
    return {"ok": False, "message": "This order has no cups to award points for."}

  points_earned = cup_count * LOYALTY_POINTS_PER_CUP
  total_points = int(user["loyalty_points"] or 0) + points_earned
  user["loyalty_points"] = total_points

  return {
    "ok": True,
    "points_earned": points_earned,
    "total_points": total_points,
  }
