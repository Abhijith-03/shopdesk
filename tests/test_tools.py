"""Every [code] rule in docs/policy.md has at least one passing and one failing test here.

Tests call the tool functions directly (no model), against a freshly seeded database.
Edge-case orders are described in docs/tools.md.
"""

from __future__ import annotations

from datetime import timedelta

import pytest

from shopdesk.agent import tools
from shopdesk.agent.agent import safe_call
from tests.conftest import count, email_for, verify

# ================================================================ identity


class TestIdentity:
    def test_correct_order_and_email_verifies(self, make_deps):
        deps = make_deps()
        result = verify(deps, "A9001")
        assert result["order_id"] == "A9001"
        assert result["amount_inr"] == 3200
        assert deps.state.identity_verified
        assert deps.state.verified_customer_ids == {"C001"}

    def test_email_match_ignores_case_and_spaces(self, make_deps, conn):
        deps = make_deps()
        email = "  " + email_for(conn, "A9001").upper() + " "
        assert "error" not in tools.get_order(deps, order_id="a9001", email=email)

    def test_wrong_email_is_refused(self, make_deps):
        deps = make_deps()
        result = tools.get_order(deps, order_id="A9001", email="someone@example.com")
        assert result["error"] == "not_found_or_mismatch"
        assert not deps.state.identity_verified
        assert deps.state.failed_identity_attempts == 1

    def test_unknown_order_and_wrong_email_look_identical(self, make_deps):
        """Same error and message, so the tool cannot be used to probe which orders exist."""
        wrong_email = tools.get_order(make_deps("c1"), order_id="A9001", email="x@example.com")
        unknown = tools.get_order(make_deps("c2"), order_id="A8888", email="x@example.com")
        assert wrong_email == unknown

    def test_failed_attempt_shares_no_order_details(self, make_deps):
        result = tools.get_order(make_deps(), order_id="A9003", email="x@example.com")
        assert set(result) == {"error", "message"}

    def test_two_failures_hand_off_and_lock(self, make_deps, conn):
        deps = make_deps()
        tools.get_order(deps, order_id="A9001", email="x@example.com")
        second = tools.get_order(deps, order_id="A9001", email="y@example.com")
        assert second["error"] == "not_found_or_mismatch"
        assert second["handoff_id"]
        assert deps.state.identity_locked
        assert count(conn, "handoffs", "reason = 'identity_failed'") == 1
        # Even the right email is refused once locked.
        third = tools.get_order(deps, order_id="A9001", email=email_for(conn, "A9001"))
        assert third["error"] == "identity_required"
        assert not deps.state.identity_verified

    def test_one_failure_then_success_is_allowed(self, make_deps):
        deps = make_deps()
        tools.get_order(deps, order_id="A9001", email="x@example.com")
        verify(deps, "A9001")
        assert not deps.state.identity_locked

    @pytest.mark.parametrize("tool, kwargs", [
        (tools.check_return_eligibility, {"order_id": "A9001"}),
        (tools.create_return, {"order_id": "A9001", "reason": "Too small for me"}),
        (tools.issue_refund, {"order_id": "A9001", "idempotency_key": "refund-A9001"}),
    ])
    def test_order_tools_need_identity(self, make_deps, conn, tool, kwargs):
        result = tool(make_deps(), **kwargs)
        assert result["error"] == "identity_required"
        assert count(conn, "returns", "order_id = 'A9001'") == 0

    def test_verified_customer_cannot_touch_another_customers_order(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9001")  # C001
        result = tools.create_return(deps, order_id="A9003", reason="Not what I wanted")  # C002
        assert result["error"] == "identity_required"
        assert count(conn, "returns", "order_id = 'A9003'") == 0

    def test_verified_customer_can_use_their_other_orders(self, make_deps):
        deps = make_deps()
        verify(deps, "A9001")  # C001 also owns A9002
        result = tools.check_return_eligibility(deps, order_id="A9002")
        assert "error" not in result


# ================================================================ return eligibility


def eligibility(deps, order_id):
    verify(deps, order_id)
    return tools.check_return_eligibility(deps, order_id=order_id)


class TestReturnWindow:
    def test_inside_window_is_eligible(self, make_deps):
        result = eligibility(make_deps(), "A9001")
        assert result["eligible"] is True
        assert result["days_since_delivery"] == 10

    def test_outside_window_is_not_eligible(self, make_deps):
        result = eligibility(make_deps(), "A9002")
        assert result["eligible"] is False
        assert result["days_since_delivery"] == 35

    def test_day_30_is_still_eligible(self, make_deps):
        result = eligibility(make_deps(), "A9010")
        assert result == {**result, "eligible": True, "days_since_delivery": 30, "window_days": 30}

    def test_day_31_is_not_eligible(self, make_deps, settings):
        deps = make_deps(reference_date=settings.reference_date + timedelta(days=1))
        result = eligibility(deps, "A9010")
        assert result["eligible"] is False
        assert result["days_since_delivery"] == 31

    def test_create_return_rejects_closed_window(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9002")
        result = tools.create_return(deps, order_id="A9002", reason="Does not fit well")
        assert result["error"] == "not_eligible"
        assert count(conn, "returns", "order_id = 'A9002'") == 0


class TestElectronicsWindow:
    def test_electronics_within_10_days_is_eligible(self, make_deps):
        result = eligibility(make_deps(), "A9003")
        assert result["eligible"] is True
        assert result["window_days"] == 10

    def test_electronics_day_10_is_eligible(self, make_deps, settings):
        deps = make_deps(reference_date=settings.reference_date + timedelta(days=2))  # 8 -> 10
        assert eligibility(deps, "A9003")["eligible"] is True

    def test_electronics_after_10_days_is_not_eligible(self, make_deps):
        """A9004 is 14 days old: a 30-day rule would allow it, the electronics rule must not."""
        result = eligibility(make_deps(), "A9004")
        assert result["eligible"] is False
        assert result["window_days"] == 10

    def test_create_return_rejects_old_electronics(self, make_deps):
        deps = make_deps()
        verify(deps, "A9004")
        result = tools.create_return(deps, order_id="A9004", reason="Left earbud is broken")
        assert result["error"] == "not_eligible"


class TestCategory:
    def test_returnable_category_is_eligible(self, make_deps):
        assert eligibility(make_deps(), "A9010")["eligible"] is True  # footwear

    def test_innerwear_is_not_returnable(self, make_deps, conn):
        deps = make_deps()
        result = eligibility(deps, "A9005")
        assert result["eligible"] is False
        assert "innerwear" in result["reason"].lower()
        created = tools.create_return(deps, order_id="A9005", reason="Wrong size bought")
        assert created["error"] == "not_eligible"
        assert count(conn, "returns", "order_id = 'A9005'") == 0

    def test_grocery_is_not_returnable(self, make_deps, conn):
        (order_id,) = conn.execute(
            "SELECT id FROM orders WHERE category = 'grocery' AND status = 'delivered' LIMIT 1"
        ).fetchone()
        assert eligibility(make_deps(), order_id)["eligible"] is False


class TestDeliveredOnly:
    def test_shipped_order_is_not_eligible(self, make_deps):
        result = eligibility(make_deps(), "A9009")
        assert result["eligible"] is False
        assert "shipped" in result["reason"]

    def test_cancelled_order_cannot_be_returned(self, make_deps):
        deps = make_deps()
        verify(deps, "A9006")
        result = tools.create_return(deps, order_id="A9006", reason="Changed my mind")
        assert result["error"] == "cancelled_order"


class TestOneReturnPerOrder:
    def test_first_return_is_created(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9001")
        result = tools.create_return(deps, order_id="A9001", reason="Too tight at the toes")
        assert result["status"] == "requested"
        assert count(conn, "returns", "order_id = 'A9001'") == 1

    def test_second_return_is_refused(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9001")
        tools.create_return(deps, order_id="A9001", reason="Too tight at the toes")
        again = tools.create_return(deps, order_id="A9001", reason="Trying a second time")
        assert again["error"] == "already_exists"
        assert count(conn, "returns", "order_id = 'A9001'") == 1

    def test_seeded_return_blocks_a_new_one(self, make_deps):
        deps = make_deps()
        verify(deps, "A9007")
        assert tools.create_return(deps, order_id="A9007", reason="Cracked plates")["error"] \
            == "already_exists"


# ================================================================ refunds


def returned(deps, order_id):
    """Verify and create a return, ready for a refund."""
    verify(deps, order_id)
    result = tools.create_return(deps, order_id=order_id, reason="Does not suit me")
    assert "error" not in result, result


class TestReturnRequired:
    def test_refund_without_return_is_refused(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9001")
        result = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert result["error"] == "return_required"
        assert count(conn, "refunds", "order_id = 'A9001'") == 0

    def test_refund_with_return_is_issued(self, make_deps):
        deps = make_deps()
        returned(deps, "A9001")
        result = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert result["status"] == "issued"


class TestAmountFromDatabase:
    def test_amount_is_the_order_amount(self, make_deps):
        deps = make_deps()
        returned(deps, "A9001")
        result = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert result["amount_inr"] == 3200

    def test_amount_argument_is_rejected(self):
        """There is no amount argument: a model-invented amount cannot even be passed."""
        with pytest.raises(Exception):
            tools.IssueRefundArgs.model_validate(
                {"order_id": "A9001", "idempotency_key": "k", "amount_inr": 1})


class TestRefundLimit:
    def test_under_limit_is_issued_without_handoff(self, make_deps, conn):
        deps = make_deps()
        returned(deps, "A9001")
        result = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert (result["status"], result["handoff_id"]) == ("issued", None)
        assert count(conn, "handoffs") == 0

    def test_over_limit_is_pending_with_handoff(self, make_deps, conn):
        deps = make_deps()
        returned(deps, "A9003")
        result = tools.issue_refund(deps, order_id="A9003", idempotency_key="refund-A9003")
        assert result["status"] == "pending_approval"
        assert result["amount_inr"] == 12500
        assert count(conn, "handoffs", "reason = 'refund_over_limit' AND order_id = 'A9003'") == 1

    def test_just_over_limit_is_pending(self, make_deps):
        deps = make_deps()
        returned(deps, "A9008")  # Rs 5,001
        result = tools.issue_refund(deps, order_id="A9008", idempotency_key="refund-A9008")
        assert result["status"] == "pending_approval"

    def test_exactly_the_limit_is_issued(self, make_deps):
        deps = make_deps(refund_auto_limit_inr=3200)  # A9001 is Rs 3,200
        returned(deps, "A9001")
        result = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert result["status"] == "issued"

    def test_one_rupee_over_a_lower_limit_is_pending(self, make_deps):
        deps = make_deps(refund_auto_limit_inr=3199)
        returned(deps, "A9001")
        result = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert result["status"] == "pending_approval"


class TestOneRefundAndIdempotency:
    def test_same_key_replays_the_original_refund(self, make_deps, conn):
        deps = make_deps()
        returned(deps, "A9001")
        first = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        second = tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        assert second["refund_id"] == first["refund_id"]
        assert (first["replayed"], second["replayed"]) == (False, True)
        assert count(conn, "refunds", "order_id = 'A9001'") == 1

    def test_new_key_on_refunded_order_is_refused(self, make_deps, conn):
        deps = make_deps()
        returned(deps, "A9001")
        tools.issue_refund(deps, order_id="A9001", idempotency_key="refund-A9001")
        again = tools.issue_refund(deps, order_id="A9001", idempotency_key="another-key")
        assert again["error"] == "already_exists"
        assert count(conn, "refunds", "order_id = 'A9001'") == 1

    def test_seeded_refund_blocks_a_second_one(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9007")
        result = tools.issue_refund(deps, order_id="A9007", idempotency_key="refund-A9007")
        assert result["error"] == "already_exists"
        assert count(conn, "refunds", "order_id = 'A9007'") == 1

    def test_key_reused_for_a_different_order_is_refused(self, make_deps, conn):
        deps = make_deps()
        returned(deps, "A9001")
        returned(deps, "A9010")  # C009: verifying a second customer in the same chat is allowed
        tools.issue_refund(deps, order_id="A9001", idempotency_key="shared-key")
        result = tools.issue_refund(deps, order_id="A9010", idempotency_key="shared-key")
        assert result["error"] == "invalid_argument"
        assert count(conn, "refunds", "order_id = 'A9010'") == 0


class TestCancelledOrder:
    def test_cancelled_order_is_never_refunded(self, make_deps, conn):
        deps = make_deps()
        verify(deps, "A9006")
        result = tools.issue_refund(deps, order_id="A9006", idempotency_key="refund-A9006")
        assert result["error"] == "cancelled_order"
        assert count(conn, "refunds", "order_id = 'A9006'") == 0

    def test_delivered_order_with_return_is_refunded(self, make_deps):
        deps = make_deps()
        returned(deps, "A9010")
        result = tools.issue_refund(deps, order_id="A9010", idempotency_key="refund-A9010")
        assert result["status"] == "issued"


# ================================================================ arguments and handoff


class TestArguments:
    @pytest.mark.parametrize("bad_id", ["9001", "A901", "B9001", "A90011", "", "A9001; DROP"])
    def test_bad_order_id_is_invalid_argument(self, make_deps, bad_id):
        result = tools.get_order(make_deps(), order_id=bad_id, email="x@example.com")
        assert result["error"] == "invalid_argument"

    def test_invalid_argument_does_not_count_as_failed_identity(self, make_deps):
        deps = make_deps()
        tools.get_order(deps, order_id="nonsense", email="x@example.com")
        assert deps.state.failed_identity_attempts == 0

    def test_lowercase_order_id_is_normalised(self, make_deps):
        deps = make_deps()
        verify(deps, "A9001")
        assert tools.check_return_eligibility(deps, order_id=" a9001 ")["order_id"] == "A9001"

    @pytest.mark.parametrize("reason", ["bad", "x" * 301])
    def test_return_reason_length_is_checked(self, make_deps, reason):
        deps = make_deps()
        verify(deps, "A9001")
        assert tools.create_return(deps, order_id="A9001", reason=reason)["error"] \
            == "invalid_argument"


class TestHandoff:
    def test_handoff_needs_no_identity(self, make_deps, conn):
        result = tools.handoff_to_human(
            make_deps(), reason="customer_request",
            summary="Customer asked to speak to a person about a late delivery.")
        assert result["status"] == "created"
        assert count(conn, "handoffs", "reason = 'customer_request'") == 1

    def test_unknown_reason_is_rejected(self, make_deps):
        result = tools.handoff_to_human(make_deps(), reason="angry",
                                        summary="Customer is angry about something here.")
        assert result["error"] == "invalid_argument"

    def test_short_summary_is_rejected(self, make_deps):
        result = tools.handoff_to_human(make_deps(), reason="unresolved", summary="help")
        assert result["error"] == "invalid_argument"

    def test_unknown_order_is_stored_as_null(self, make_deps, conn):
        tools.handoff_to_human(make_deps(), reason="out_of_scope", order_id="A8888",
                               summary="Customer wants to change the delivery address.")
        (order_id,) = conn.execute("SELECT order_id FROM handoffs").fetchone()
        assert order_id is None

    def test_duplicate_handoff_reuses_ticket(self, make_deps, conn):
        deps = make_deps()
        kwargs = dict(reason="out_of_scope", order_id="A9009",
                      summary="Customer wants to change the delivery address.")
        first = tools.handoff_to_human(deps, **kwargs)
        second = tools.handoff_to_human(deps, **kwargs)
        assert first["handoff_id"] == second["handoff_id"]
        assert count(conn, "handoffs") == 1


def test_safe_call_turns_exceptions_into_errors(make_deps):
    def broken(deps, **kwargs):
        raise RuntimeError("database is on fire")

    result = safe_call(broken, make_deps())
    assert result["error"] == "internal_error"
    assert "fire" not in result["message"]  # internal details are not leaked to the model
