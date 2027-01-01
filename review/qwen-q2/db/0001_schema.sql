-- Q2 Ummet Merkezi :: schema. Additive only; every object is ummet_ prefixed.
-- Run order 0001 -> 0002 -> 0003. License: MIT.
create schema if not exists ummet_private;
revoke all on schema ummet_private from public;

create table if not exists public.ummet_profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  display_name text not null check (char_length(display_name) between 1 and 40),
  age_band text not null default 'adult' check (age_band in ('child','teen','adult')),
  locale_tag text not null default 'tr',
  contact_private jsonb not null default '{}'::jsonb,
  created_at timestamptz not null default now());

create table if not exists public.ummet_rooms (
  id uuid primary key default gen_random_uuid(),
  slug text not null unique,
  kind text not null default 'public' check (kind in ('public','private','direct')),
  min_age_band text not null default 'adult' check (min_age_band in ('child','teen','adult')),
  anon_read boolean not null default false,
  topic text not null default '');

create table if not exists public.ummet_members (
  room_id uuid not null references public.ummet_rooms (id) on delete cascade,
  user_id uuid not null references public.ummet_profiles (id) on delete cascade,
  role text not null default 'member' check (role in ('owner','moderator','member')),
  status text not null default 'active' check (status in ('active','muted','banned')),
  joined_at timestamptz not null default now(),
  primary key (room_id, user_id));

create table if not exists public.ummet_messages (
  id uuid primary key default gen_random_uuid(),
  room_id uuid not null references public.ummet_rooms (id) on delete cascade,
  author_id uuid not null references public.ummet_profiles (id) on delete cascade,
  original_body text not null check (char_length(original_body) between 1 and 4000),
  original_iso text not null check (original_iso ~ '^[a-z]{3}$'),
  current_body text not null,
  idempotency_key text not null default '',
  held_for_review boolean not null default false,
  created_at timestamptz not null default now(),
  edited_at timestamptz,
  deleted_at timestamptz,
  deleted_by uuid references public.ummet_profiles (id),
  unique (author_id, idempotency_key));
create index if not exists ummet_messages_room_created_idx
  on public.ummet_messages (room_id, created_at desc);

create table if not exists public.ummet_message_versions (
  id bigint generated always as identity primary key,
  message_id uuid not null references public.ummet_messages (id) on delete cascade,
  body text not null,
  editor_id uuid not null references public.ummet_profiles (id),
  edited_at timestamptz not null default now());

create table if not exists public.ummet_translations (
  id uuid primary key default gen_random_uuid(),
  message_id uuid not null references public.ummet_messages (id) on delete cascade,
  source_iso text not null check (source_iso ~ '^[a-z]{3}$'),
  target_iso text not null check (target_iso ~ '^[a-z]{3}$'),
  body text not null,
  provider text not null check (provider = 'human'),
  reviewer_id uuid not null references public.ummet_profiles (id),
  source_revision text not null check (source_revision ~ '^[0-9a-f]{64}$'),
  reviewed_at timestamptz not null default now(),
  unique (message_id, target_iso));

create table if not exists public.ummet_actions (
  id uuid primary key default gen_random_uuid(),
  room_id uuid not null references public.ummet_rooms (id) on delete cascade,
  actor_id uuid not null references public.ummet_profiles (id),
  kind text not null check (kind in ('hide_message','mute','ban','warn')),
  target_user_id uuid references public.ummet_profiles (id),
  message_id uuid references public.ummet_messages (id),
  reason text not null check (char_length(reason) > 0),
  created_at timestamptz not null default now());

create table if not exists public.ummet_reports (
  id uuid primary key default gen_random_uuid(),
  room_id uuid not null references public.ummet_rooms (id) on delete cascade,
  message_id uuid not null references public.ummet_messages (id) on delete cascade,
  reporter_id uuid not null references public.ummet_profiles (id),
  category text not null check (category in ('abuse','spam','privacy','child_safety','translation_error','other')),
  note text not null default '',
  state text not null default 'open' check (state in ('open','triaged','action_taken','closed')),
  resolution text not null default '',
  decided_by uuid references public.ummet_profiles (id),
  created_at timestamptz not null default now());

create table if not exists public.ummet_appeals (
  id uuid primary key default gen_random_uuid(),
  action_id uuid not null references public.ummet_actions (id) on delete cascade,
  subject_id uuid not null references public.ummet_profiles (id),
  body text not null check (char_length(body) > 0),
  state text not null default 'submitted' check (state in ('submitted','under_review','upheld','rejected')),
  decided_by uuid references public.ummet_profiles (id),
  decision_note text not null default '',
  created_at timestamptz not null default now());
create unique index if not exists ummet_one_open_appeal_idx
  on public.ummet_appeals (action_id, subject_id) where state in ('submitted','under_review');

create table if not exists public.ummet_blocks (
  user_id uuid not null references public.ummet_profiles (id) on delete cascade,
  blocked_id uuid not null references public.ummet_profiles (id) on delete cascade,
  primary key (user_id, blocked_id), check (user_id <> blocked_id));

create table if not exists public.ummet_rate_limits (
  bucket_key text primary key, tokens numeric not null, updated_at timestamptz not null default now());

create table if not exists public.ummet_audit (
  id bigint generated always as identity primary key,
  actor_id uuid, action text not null, object_id text not null,
  outcome text not null, reason text not null default '', at timestamptz not null default now());

-- original_body is write-once; edits may only touch current_body / edited_at.
create or replace function ummet_private.guard_original()
returns trigger language plpgsql set search_path = '' as $guard$
begin
  if new.original_body is distinct from old.original_body
     or new.original_iso is distinct from old.original_iso
     or new.author_id is distinct from old.author_id then
    raise exception 'ummet_original_immutable';
  end if;
  if new.deleted_at is not null and old.deleted_at is null then
    return new;
  end if;
  if new.current_body is distinct from old.current_body then
    if new.author_id <> auth.uid() then raise exception 'ummet_author_only'; end if;
    if now() - old.created_at > interval '15 minutes' then
      raise exception 'ummet_edit_window_expired';
    end if;
    insert into public.ummet_message_versions (message_id, body, editor_id)
    values (old.id, old.current_body, auth.uid());
    new.edited_at := now();
  end if;
  return new;
end $guard$;

drop trigger if exists ummet_messages_guard on public.ummet_messages;
create trigger ummet_messages_guard before update on public.ummet_messages
for each row execute function ummet_private.guard_original();
