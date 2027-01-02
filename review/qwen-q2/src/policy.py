"""Q2 authorization reference model, mirroring db/0002_rls.sql.

This module is NOT the production enforcement point: PostgreSQL RLS is.
Reason codes are stable and asserted by the test-suite. License: MIT.
"""
from dataclasses import dataclass
from .model import (AGE_ADULT, AGE_CHILD, AGE_TEEN, ROLE_MODERATOR, ROLE_OWNER,
                    STATUS_BANNED, STATUS_MUTED, ROOM_DIRECT, ROOM_PUBLIC,
                    EDIT_WINDOW_SECONDS, APPEAL_WINDOW_SECONDS)

A_ROOM_READ, A_ROOM_JOIN = "room.read", "room.join"
A_MSG_CREATE, A_MSG_EDIT, A_MSG_DELETE = "message.create", "message.edit", "message.delete"
A_MSG_TRANSLATE, A_REPORT_CREATE, A_REPORT_TRIAGE = "message.translate", "report.create", "report.triage"
A_MOD_ACT, A_APPEAL_CREATE, A_APPEAL_DECIDE = "moderation.act", "appeal.create", "appeal.decide"
A_PROFILE_READ, A_DM_CREATE = "profile.read", "dm.create"
AGE_ORDER = {AGE_CHILD: 0, AGE_TEEN: 1, AGE_ADULT: 2}


@dataclass(frozen=True)
class Decision:
    allowed: bool
    code: str

    def __bool__(self):
        return self.allowed


ALLOW = Decision(True, "ok")


def deny(code):
    return Decision(False, code)


def is_staff(membership):
    return bool(membership) and membership.status == "active" and membership.role in (ROLE_OWNER, ROLE_MODERATOR)


class PolicyEngine:
    """Stateless predicate evaluation. Every denial carries a machine-readable code."""

    def check(self, action, actor=None, room=None, membership=None, message=None,
              target_profile=None, action_record=None, now=0.0, open_appeal_count=0):
        if actor is None:
            if action == A_ROOM_READ and room is not None and room.kind == ROOM_PUBLIC and room.anon_read:
                return ALLOW
            return deny("anon_forbidden")
        if membership is not None and membership.user_id != actor.id:
            return deny("membership_actor_mismatch")
        if actor.age_band not in AGE_ORDER or (room is not None and room.min_age_band not in AGE_ORDER):
            return deny("invalid_age_band")
        if membership is not None and membership.status == STATUS_BANNED:
            return deny("banned")

        if action == A_ROOM_READ:
            if room is None:
                return deny("room_missing")
            if room.kind == ROOM_PUBLIC and room.anon_read:
                return ALLOW
            if membership is None or membership.room_id != room.id:
                return deny("membership_required")
            return ALLOW

        if action == A_ROOM_JOIN:
            if room is None:
                return deny("room_missing")
            if room.kind != ROOM_PUBLIC:
                return deny("private_room_invite_only")
            if AGE_ORDER[actor.age_band] < AGE_ORDER[room.min_age_band]:
                return deny("room_age_gate")
            return ALLOW

        if action == A_MSG_CREATE:
            if membership is None or room is None or membership.room_id != room.id:
                return deny("membership_required")
            if membership.status == STATUS_MUTED:
                return deny("muted")
            if AGE_ORDER[actor.age_band] < AGE_ORDER[room.min_age_band]:
                return deny("room_age_gate")
            return ALLOW

        if action in (A_MSG_EDIT, A_MSG_DELETE, A_MSG_TRANSLATE):
            if message is None:
                return deny("message_missing")
            if membership is None or membership.room_id != message.room_id:
                return deny("membership_required")
            if message.is_deleted:
                return deny("message_deleted")
            if action == A_MSG_TRANSLATE:
                return ALLOW
            if action == A_MSG_EDIT:
                if message.author_id != actor.id:
                    return deny("author_only")
                if membership.status == STATUS_MUTED:
                    return deny("muted")
                if now < message.created_at or now - message.created_at > EDIT_WINDOW_SECONDS:
                    return deny("edit_window_expired")
                return ALLOW
            if message.author_id == actor.id or is_staff(membership):
                return ALLOW
            return deny("moderator_only")

        if action == A_REPORT_CREATE:
            if message is None or membership is None or membership.room_id != message.room_id:
                return deny("membership_required")
            return ALLOW

        if action in (A_REPORT_TRIAGE, A_MOD_ACT, A_APPEAL_DECIDE):
            if not is_staff(membership):
                return deny("moderator_only")
            if room is None and action_record is None:
                return deny("room_missing")
            if room is not None and membership.room_id != room.id:
                return deny("cross_room_forbidden")
            if action_record is not None and membership.room_id != action_record.room_id:
                return deny("cross_room_forbidden")
            if action == A_MOD_ACT and target_profile is not None and target_profile.id == actor.id:
                return deny("self_action_forbidden")
            return ALLOW

        if action == A_APPEAL_CREATE:
            if action_record is None:
                return deny("action_missing")
            if action_record.target_user_id != actor.id:
                return deny("appeal_subject_only")
            if now - action_record.created_at > APPEAL_WINDOW_SECONDS:
                return deny("appeal_window_expired")
            if open_appeal_count > 0:
                return deny("appeal_already_open")
            return ALLOW

        if action == A_PROFILE_READ:
            if target_profile is None:
                return deny("profile_missing")
            if target_profile.id == actor.id:
                return ALLOW
            return deny("co_membership_unverified")

        if action == A_DM_CREATE:
            if target_profile is None:
                return deny("profile_missing")
            if actor.is_minor or target_profile.is_minor:
                return deny("minor_dm_forbidden")
            if target_profile.id in actor.blocked or actor.id in target_profile.blocked:
                return deny("blocked")
            if target_profile.id == actor.id:
                return deny("self_action_forbidden")
            return ALLOW

        return deny("unknown_action")


def public_profile(profile, viewer_id):
    """PII minimisation: contact_private never leaves the owner's own view."""
    data = {"id": profile.id, "display_name": profile.display_name,
            "age_band": profile.age_band, "locale_tag": profile.locale_tag}
    if profile.id == viewer_id:
        data["contact_private"] = dict(profile.contact_private)
    return data
