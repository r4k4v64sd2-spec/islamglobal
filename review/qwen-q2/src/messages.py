"""Q2 message lifecycle: original preserved, edits versioned, deletes are tombstones.

Invariant: original_body is written once and never mutated. Edits append a version
and change only current_body. A translation is bound to the exact source revision.
License: MIT.
"""
from .model import Message, MessageVersion, EDIT_WINDOW_SECONDS


class MessageError(RuntimeError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def new_message(msg_id, room_id, author_id, body, iso, now, idempotency_key=""):
    if not body or not body.strip():
        raise MessageError("empty_body")
    return Message(id=msg_id, room_id=room_id, author_id=author_id, original_body=body,
                   original_iso=iso, created_at=now, idempotency_key=idempotency_key)


def edit_message(message, new_body, editor_id, now):
    if message.author_id != editor_id:
        raise MessageError("author_only")
    if message.is_deleted:
        raise MessageError("message_deleted")
    if not new_body or not new_body.strip():
        raise MessageError("empty_body")
    if now < message.created_at or now - message.created_at > EDIT_WINDOW_SECONDS:
        raise MessageError("edit_window_expired")
    if new_body == message.current_body:
        return message
    message.versions.append(MessageVersion(body=message.current_body, edited_at=now, editor_id=editor_id))
    message.current_body = new_body
    message.edited_at = now
    return message


def soft_delete(message, actor_id, now, membership=None):
    """Tombstone only. The row is retained for abuse investigation; no hard delete."""
    if message.is_deleted:
        raise MessageError("message_deleted")
    staff = membership is not None and membership.user_id == actor_id and membership.room_id == message.room_id and membership.role in ("owner","moderator") and membership.status == "active"
    if actor_id != message.author_id and not staff:
        raise MessageError("moderator_only")
    if now <= 0 or now < message.created_at:
        raise MessageError("invalid_time")
    message.deleted_at = now
    message.deleted_by = actor_id
    return message


def attach_translation(message, translation):
    if message.is_deleted or message.held_for_review:
        raise MessageError("message_unavailable")
    if translation.source_iso != message.original_iso or translation.target_iso == translation.source_iso or not translation.body.strip():
        raise MessageError("translation_identity_mismatch")
    if translation.message_id != message.id:
        raise MessageError("message_mismatch")
    if translation.source_revision != message.revision:
        raise MessageError("stale_source_revision")
    if not translation.is_human_reviewed:
        raise MessageError("review_missing")
    if any(t.target_iso == translation.target_iso for t in message.translations):
        raise MessageError("duplicate_target")
    message.translations.append(translation)
    return translation


def member_view(message):
    if message.is_deleted or message.held_for_review:
        return {"id": message.id, "deleted": message.is_deleted, "body": None, "original_body": None,
                "edited": bool(message.edited_at), "translations": []}
    return {"id": message.id, "deleted": False, "body": message.current_body,
            "original_body": message.original_body, "original_iso": message.original_iso,
            "edited": bool(message.edited_at), "edit_count": len(message.versions),
            "translations": [{"target_iso": t.target_iso, "body": t.body, "provider": t.provider,
                              "reviewer_id": t.reviewer_id, "stale": t.source_revision != message.revision}
                             for t in message.translations]}


def moderator_view(message):
    data = member_view(message)
    data["retained_body"] = message.current_body
    data["retained_original"] = message.original_body
    data["deleted_by"] = message.deleted_by
    data["versions"] = [{"body": v.body, "edited_at": v.edited_at} for v in message.versions]
    return data
