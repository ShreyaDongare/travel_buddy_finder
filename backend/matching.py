"""Preference-based matching algorithm (score 0-100).

Destination 30 | Date overlap 20 | Budget 15 | Interests 15
Travel style 10 | Pace 5 | Accommodation 5 | Experience 5
"""
from backend.db import q


def score_pair(me, other, my_interests, other_interests):
    """Return (score, reasons, common_interests) for one pair of travelers."""
    score, reasons = 0, []

    # 1. Destination (30)
    my_city = (me.get("destination_city") or "").lower()
    ot_city = (other.get("destination_city") or "").lower()
    my_country = (me.get("destination_country") or "").lower()
    ot_country = (other.get("destination_country") or "").lower()
    if my_city and my_city == ot_city:
        score += 30
        reasons.append("Same city")
    elif my_country and my_country == ot_country:
        score += 15
        reasons.append("Same country")

    # 2. Date overlap (up to 20)
    try:
        a_from, a_to = me.get("travel_date_from"), me.get("travel_date_to")
        b_from, b_to = other.get("travel_date_from"), other.get("travel_date_to")
        if all([a_from, a_to, b_from, b_to]):
            overlap = (min(a_to, b_to) - max(a_from, b_from)).days
            if overlap >= 0:
                score += min(20, overlap + 8)
                reasons.append("Dates overlap")
    except (TypeError, AttributeError):
        pass

    # 3. Budget (up to 15)
    try:
        my_mid = (float(me["budget_min"]) + float(me["budget_max"])) / 2
        ot_mid = (float(other["budget_min"]) + float(other["budget_max"])) / 2
        diff = abs(my_mid - ot_mid) / max(my_mid, ot_mid, 1) * 100
        if diff <= 20:
            score += 15
            reasons.append("Similar budget")
        elif diff <= 40:
            score += 8
            reasons.append("Compatible budget")
    except (TypeError, KeyError, ValueError):
        pass

    # 4. Shared interests (up to 15) - set intersection
    common = my_interests & other_interests
    if common:
        score += min(15, len(common) * 3)
        reasons.append(f"{len(common)} shared interests")

    # 5-8. Exact-match preferences
    for field, pts, label in (
        ("travel_style", 10, "Same travel style"),
        ("travel_pace", 5, "Same pace"),
        ("accommodation_pref", 5, "Same accommodation"),
        ("experience_level", 5, "Similar experience"),
    ):
        if me.get(field) and me.get(field) == other.get(field):
            score += pts
            reasons.append(label)

    return min(100, score), reasons, sorted(common)[:5]


def compute_matches(conn, uid, profile, interests, limit=12):
    """Score every other visible traveler against `profile`, best first."""
    rows = q(conn, """
        SELECT u.id, u.full_name, u.age, u.gender, u.bio, u.country, u.city,
               tp.destination_country, tp.destination_city,
               tp.travel_date_from, tp.travel_date_to,
               tp.budget_min, tp.budget_max, tp.travel_style,
               tp.accommodation_pref, tp.travel_pace, tp.experience_level
        FROM travel_profiles tp
        JOIN users u ON u.id = tp.user_id
        WHERE tp.user_id != %s AND tp.profile_visible = 1
    """, (uid,))

    # one query for everyone's interests instead of one per user
    interest_rows = q(conn, "SELECT user_id, interest FROM user_interests")
    by_user = {}
    for r in interest_rows:
        by_user.setdefault(r["user_id"], set()).add(r["interest"])

    my_interests = {i["interest"] for i in interests}
    matches = []
    for other in rows:
        score, reasons, common = score_pair(
            profile, other, my_interests, by_user.get(other["id"], set()))
        if score > 0:
            other.update(score=score, reasons=reasons, common_interests=common)
            matches.append(other)

    matches.sort(key=lambda m: m["score"], reverse=True)
    return matches[:limit]
