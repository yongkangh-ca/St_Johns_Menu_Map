"""Checks menu_map/serving_times.py: which part of a menu is served at which moment."""

from datetime import datetime

from menu_map.serving_times import ServingTimes, read_days_from_text, read_hours_from_text

MONDAY_NOON = datetime(2026, 12, 28, 12, 0)
MONDAY_EVENING = datetime(2026, 12, 28, 18, 0)
THURSDAY_NOON = datetime(2026, 12, 31, 12, 0)


def test_lunch_is_served_at_noon_but_not_in_the_evening():
    lunch = read_hours_from_text("available from 11:30 am to 3:00 pm")
    assert lunch.includes(MONDAY_NOON)
    assert not lunch.includes(MONDAY_EVENING)
    assert lunch.is_on_day_of(MONDAY_EVENING)
    assert lunch.describe() == "11:30 AM to 3:00 PM"


def test_an_offer_for_monday_to_wednesday_is_not_served_on_thursday():
    early_week = read_days_from_text("EARLY WEEK SPECIAL (MONDAY TO WEDNESDAY)")
    assert early_week.includes(MONDAY_NOON)
    assert not early_week.includes(THURSDAY_NOON)
    assert early_week.describe() == "Mon to Wed"


def test_a_range_of_days_can_continue_past_sunday():
    assert read_days_from_text("Friday to Monday").days == (4, 5, 6, 0)


def test_text_without_days_or_hours_gives_none():
    assert read_days_from_text("LUNCH SPECIAL") is None
    assert read_hours_from_text("LUNCH SPECIAL") is None


def test_noon_and_midnight_are_understood():
    hours = read_hours_from_text("12:00 am - 12:30 pm")
    assert (hours.start_minute, hours.end_minute) == (0, 12 * 60 + 30)


def test_all_day_every_day_needs_no_description():
    assert ServingTimes().is_always
    assert ServingTimes().describe() == ""
