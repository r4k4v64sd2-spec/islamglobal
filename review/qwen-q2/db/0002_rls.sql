-- REVIEW ONLY. This migration deliberately disables all client access.
-- Original migration unsafe (cross-room edits, self-join, contact privacy, tombstones,
-- arbitrary role changes). Do not apply to existing or production schemas.
begin;
alter table public.ummet_profiles enable row level security;
alter table public.ummet_rooms enable row level security;
alter table public.ummet_members enable row level security;
alter table public.ummet_messages enable row level security;
alter table public.ummet_message_versions enable row level security;
alter table public.ummet_translations enable row level security;
alter table public.ummet_actions enable row level security;
alter table public.ummet_reports enable row level security;
alter table public.ummet_appeals enable row level security;
alter table public.ummet_blocks enable row level security;
alter table public.ummet_rate_limits enable row level security;
alter table public.ummet_audit enable row level security;
revoke all on schema ummet_private from public, anon, authenticated;
revoke all on public.ummet_profiles, public.ummet_rooms, public.ummet_members,
  public.ummet_messages, public.ummet_message_versions, public.ummet_translations,
  public.ummet_actions, public.ummet_reports, public.ummet_appeals, public.ummet_blocks,
  public.ummet_rate_limits, public.ummet_audit from public, anon, authenticated;
commit;
