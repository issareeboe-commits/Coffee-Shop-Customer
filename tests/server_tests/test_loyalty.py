import uuid

import anvil.users
import pytest
from anvil.tables import app_tables, query as q
from M3_App.Loyalty import redeem_reward


@pytest.fixture
def make_customer():
  def create(points):
    user = app_tables.users.add_row(
      email="rewards-{}@example.com".format(uuid.uuid4().hex),
      enabled=True,
      loyalty_points=points,
    )
    anvil.users.force_login(user)
    return user

  yield create
  anvil.users.logout()


def test_redeem_reward_deducts_catalog_cost(make_customer):
  user = make_customer(60)

  result = redeem_reward("cookies")

  assert result["ok"] is True
  assert result["points_spent"] == 25
  assert result["total_points"] == 35
  user.refresh(q.fetch_only("loyalty_points"))
  assert user["loyalty_points"] == 35
  redemption = app_tables.reward_redemptions.get(user=user)
  assert redemption is not None
  assert redemption["reward_id"] == "cookies"
  assert redemption["points_spent"] == 25
  assert redemption["status"] == "pending"


def test_redeem_reward_rejects_insufficient_points(make_customer):
  user = make_customer(20)

  result = redeem_reward("cookies")

  assert result["ok"] is False
  assert result["total_points"] == 20
  assert user["loyalty_points"] == 20
  assert app_tables.reward_redemptions.get(user=user) is None


def test_redeem_reward_rejects_unknown_reward(make_customer):
  user = make_customer(100)

  result = redeem_reward("unlisted-reward")

  assert result["ok"] is False
  assert result["total_points"] == 100
  assert user["loyalty_points"] == 100
  assert app_tables.reward_redemptions.get(user=user) is None
