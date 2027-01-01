"""Q2 complaint + appeal workflow.

The engine validates transitions and actor authority only. Every terminal state
requires an explicit human decision payload. No auto-approval. License: MIT.
"""
from .model import Appeal, ModerationAction, Report

REPORT_TRANSITIONS = {"open": {"triaged", "closed"}, "triaged": {"action_taken", "closed"},
                      "action_taken": {"closed"}, "closed": set()}
APPEAL_TRANSITIONS = {"submitted": {"under_review"}, "under_review": {"upheld", "rejected"},
                      "upheld": set(), "rejected": set()}


class WorkflowError(RuntimeError):
    def __init__(self, code):
        super().__init__(code)
        self.code = code


def create_report(report_id, room_id, message_id, reporter_id, category, note, now):
    if category not in ("abuse", "spam", "privacy", "child_safety", "translation_error", "other"):
        raise WorkflowError("unknown_category")
    return Report(id=report_id, room_id=room_id, message_id=message_id, reporter_id=reporter_id,
                  category=category, note=note, created_at=now)


def transition_report(report, new_state, actor_id, note, is_staff):
    if not is_staff:
        raise WorkflowError("moderator_only")
    if new_state not in REPORT_TRANSITIONS.get(report.state, set()):
        raise WorkflowError("illegal_transition")
    if new_state in ("action_taken", "closed") and not note.strip():
        raise WorkflowError("human_decision_required")
    report.state = new_state
    report.decided_by = actor_id
    report.resolution = note
    return report


def create_action(action_id, room_id, actor_id, kind, target_user_id, message_id, reason, now):
    if kind not in ("hide_message", "mute", "ban", "warn"):
        raise WorkflowError("unknown_action_kind")
    if not reason.strip():
        raise WorkflowError("human_decision_required")
    return ModerationAction(id=action_id, room_id=room_id, actor_id=actor_id, kind=kind,
                            target_user_id=target_user_id, message_id=message_id,
                            reason=reason, created_at=now)


def create_appeal(appeal_id, action, subject_id, text, now, window_seconds, open_count):
    if action.target_user_id != subject_id:
        raise WorkflowError("appeal_subject_only")
    if now - action.created_at > window_seconds:
        raise WorkflowError("appeal_window_expired")
    if open_count > 0:
        raise WorkflowError("appeal_already_open")
    if not text.strip():
        raise WorkflowError("empty_appeal")
    return Appeal(id=appeal_id, action_id=action.id, subject_id=subject_id, text=text, created_at=now)


def transition_appeal(appeal, new_state, actor_id, note, is_staff):
    if not is_staff:
        raise WorkflowError("moderator_only")
    if actor_id == appeal.subject_id:
        raise WorkflowError("self_decision_forbidden")
    if new_state not in APPEAL_TRANSITIONS.get(appeal.state, set()):
        raise WorkflowError("illegal_transition")
    if new_state in ("upheld", "rejected") and not note.strip():
        raise WorkflowError("human_decision_required")
    appeal.state = new_state
    appeal.decided_by = actor_id
    appeal.decision_note = note
    return appeal
