"""Q2 domain model. Pure dataclasses, no I/O, no network. License: MIT."""
from dataclasses import dataclass, field
import hashlib

AGE_CHILD, AGE_TEEN, AGE_ADULT = "child", "teen", "adult"
ROLE_OWNER, ROLE_MODERATOR, ROLE_MEMBER = "owner", "moderator", "member"
STATUS_ACTIVE, STATUS_MUTED, STATUS_BANNED = "active", "muted", "banned"
ROOM_PUBLIC, ROOM_PRIVATE, ROOM_DIRECT = "public", "private", "direct"
EDIT_WINDOW_SECONDS = 900
APPEAL_WINDOW_SECONDS = 30 * 86400


def revision_of(body: str) -> str:
    return hashlib.sha256(body.encode("utf-8")).hexdigest()


@dataclass
class Profile:
    id: str
    display_name: str
    age_band: str = AGE_ADULT
    locale_tag: str = "tr"
    created_at: float = 0.0
    blocked: set = field(default_factory=set)
    contact_private: dict = field(default_factory=dict)  # never exposed to others

    @property
    def is_minor(self) -> bool:
        return self.age_band in (AGE_CHILD, AGE_TEEN)


@dataclass
class Room:
    id: str
    slug: str
    kind: str = ROOM_PUBLIC
    min_age_band: str = AGE_ADULT
    anon_read: bool = False
    topic: str = ""


@dataclass
class Membership:
    room_id: str
    user_id: str
    role: str = ROLE_MEMBER
    status: str = STATUS_ACTIVE
    joined_at: float = 0.0


@dataclass
class MessageVersion:
    body: str
    edited_at: float
    editor_id: str


@dataclass
class Translation:
    message_id: str
    source_iso: str
    target_iso: str
    body: str
    provider: str
    reviewer_id: str
    reviewed_at: float
    source_revision: str

    @property
    def is_human_reviewed(self) -> bool:
        return self.provider == "human" and bool(self.reviewer_id)


@dataclass
class Message:
    id: str
    room_id: str
    author_id: str
    original_body: str
    original_iso: str
    created_at: float
    idempotency_key: str = ""
    current_body: str = ""
    edited_at: float = 0.0
    deleted_at: float = 0.0
    deleted_by: str = ""
    held_for_review: bool = False
    versions: list = field(default_factory=list)
    translations: list = field(default_factory=list)

    def __post_init__(self):
        if not self.current_body:
            self.current_body = self.original_body

    @property
    def revision(self) -> str:
        return revision_of(self.original_body)

    @property
    def is_deleted(self) -> bool:
        return self.deleted_at > 0


@dataclass
class ModerationAction:
    id: str
    room_id: str
    actor_id: str
    kind: str
    target_user_id: str = ""
    message_id: str = ""
    reason: str = ""
    created_at: float = 0.0


@dataclass
class Report:
    id: str
    room_id: str
    message_id: str
    reporter_id: str
    category: str
    note: str = ""
    created_at: float = 0.0
    state: str = "open"
    resolution: str = ""
    decided_by: str = ""


@dataclass
class Appeal:
    id: str
    action_id: str
    subject_id: str
    text: str
    created_at: float = 0.0
    state: str = "submitted"
    decided_by: str = ""
    decision_note: str = ""


@dataclass
class AuditEntry:
    at: float
    actor_id: str
    action: str
    object_id: str
    outcome: str
    reason: str = ""
