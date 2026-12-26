-- Reviewed against the configured project with read-only zero-row checks on
-- 2026-12-26. Apply in the Supabase SQL Editor after reviewing existing
-- constraints and backups. This migration does not create a storage bucket;
-- the mobile app currently has no image upload implementation.

begin;

alter table public.profiles
  add column if not exists education text,
  add column if not exists height integer,
  add column if not exists languages jsonb,
  add column if not exists interests jsonb,
  add column if not exists hobbies jsonb,
  add column if not exists dating_intention text,
  add column if not exists smoking text,
  add column if not exists drinking text,
  add column if not exists diet text,
  add column if not exists fitness text,
  add column if not exists pets text,
  add column if not exists relationship_preferences jsonb,
  add column if not exists profile_prompts jsonb;

alter table public.preferences
  add column if not exists gender text,
  add column if not exists distance_km integer;

alter table public.messages
  add column if not exists receiver_id uuid,
  add column if not exists updated_at timestamptz,
  add column if not exists is_read boolean not null default false,
  add column if not exists read_at timestamptz;

update public.messages as message
set receiver_id = case
      when message.sender_id = matched.user1_id then matched.user2_id
      else matched.user1_id
    end,
    updated_at = coalesce(message.updated_at, message.created_at)
from public.matches as matched
where message.match_id = matched.id
  and message.receiver_id is null
  and message.sender_id in (matched.user1_id, matched.user2_id);

create table if not exists public.passes (
  id uuid primary key default gen_random_uuid(),
  passer_id uuid not null references auth.users(id) on delete cascade,
  passed_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  constraint passes_not_self check (passer_id <> passed_id),
  constraint passes_unique_pair unique (passer_id, passed_id)
);

create table if not exists public.blocks (
  id uuid primary key default gen_random_uuid(),
  blocker_id uuid not null references auth.users(id) on delete cascade,
  blocked_id uuid not null references auth.users(id) on delete cascade,
  created_at timestamptz not null default now(),
  constraint blocks_not_self check (blocker_id <> blocked_id),
  constraint blocks_unique_pair unique (blocker_id, blocked_id)
);

create table if not exists public.reports (
  id uuid primary key default gen_random_uuid(),
  reporter_id uuid not null references auth.users(id) on delete cascade,
  reported_id uuid not null references auth.users(id) on delete cascade,
  reason text not null check (length(trim(reason)) > 0),
  created_at timestamptz not null default now(),
  constraint reports_not_self check (reporter_id <> reported_id)
);

create index if not exists messages_match_created_idx
  on public.messages (match_id, created_at desc);
create index if not exists messages_match_receiver_read_idx
  on public.messages (match_id, receiver_id, is_read);
create unique index if not exists matches_unique_unordered_pair_idx
  on public.matches (least(user1_id, user2_id), greatest(user1_id, user2_id));
create index if not exists passes_passer_created_idx
  on public.passes (passer_id, created_at desc);
create index if not exists blocks_blocked_idx
  on public.blocks (blocked_id);

create or replace function public.unmatch_users(p_user1_id uuid, p_user2_id uuid)
returns text
language plpgsql
security definer
set search_path = public, pg_temp
as $function$
declare
  matched_id uuid;
begin
  if p_user1_id = p_user2_id then
    raise exception 'Users must be different';
  end if;

  select matched.id into matched_id
  from public.matches as matched
  where (matched.user1_id = p_user1_id and matched.user2_id = p_user2_id)
     or (matched.user1_id = p_user2_id and matched.user2_id = p_user1_id)
  for update;

  if matched_id is null then
    return 'not_found';
  end if;

  delete from public.messages where match_id = matched_id;
  delete from public.matches where id = matched_id;
  return 'unmatched';
end;
$function$;

revoke all on function public.unmatch_users(uuid, uuid) from public, anon, authenticated;
grant execute on function public.unmatch_users(uuid, uuid) to service_role;

alter table public.profiles enable row level security;
alter table public.preferences enable row level security;
alter table public.likes enable row level security;
alter table public.matches enable row level security;
alter table public.messages enable row level security;
alter table public.passes enable row level security;
alter table public.blocks enable row level security;
alter table public.reports enable row level security;

grant select, insert, update on public.profiles to authenticated;
grant select, insert, update on public.preferences to authenticated;
grant select, insert on public.likes to authenticated;
grant select on public.matches to authenticated;
grant select, insert, update on public.messages to authenticated;
grant select, insert, update on public.passes to authenticated;
grant select, insert, update on public.blocks to authenticated;
grant select, insert on public.reports to authenticated;

drop policy if exists profiles_authenticated_read on public.profiles;
create policy profiles_authenticated_read on public.profiles
  for select to authenticated using (true);
drop policy if exists profiles_owner_insert on public.profiles;
create policy profiles_owner_insert on public.profiles
  for insert to authenticated with check (id = auth.uid());
drop policy if exists profiles_owner_update on public.profiles;
create policy profiles_owner_update on public.profiles
  for update to authenticated using (id = auth.uid()) with check (id = auth.uid());

drop policy if exists preferences_owner_all on public.preferences;
create policy preferences_owner_all on public.preferences
  for all to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());

drop policy if exists likes_participant_read on public.likes;
create policy likes_participant_read on public.likes
  for select to authenticated using (liker_id = auth.uid() or liked_id = auth.uid());
drop policy if exists likes_owner_insert on public.likes;
create policy likes_owner_insert on public.likes
  for insert to authenticated with check (liker_id = auth.uid() and liker_id <> liked_id);

drop policy if exists matches_participant_read on public.matches;
create policy matches_participant_read on public.matches
  for select to authenticated using (user1_id = auth.uid() or user2_id = auth.uid());

drop policy if exists messages_participant_read on public.messages;
create policy messages_participant_read on public.messages
  for select to authenticated using (
    exists (
      select 1 from public.matches as matched
      where matched.id = messages.match_id
        and auth.uid() in (matched.user1_id, matched.user2_id)
    )
  );
drop policy if exists messages_participant_insert on public.messages;
create policy messages_participant_insert on public.messages
  for insert to authenticated with check (
    sender_id = auth.uid()
    and exists (
      select 1 from public.matches as matched
      where matched.id = messages.match_id
        and auth.uid() in (matched.user1_id, matched.user2_id)
        and receiver_id in (matched.user1_id, matched.user2_id)
        and receiver_id <> auth.uid()
    )
  );
drop policy if exists messages_receiver_update on public.messages;
create policy messages_receiver_update on public.messages
  for update to authenticated using (
    receiver_id = auth.uid()
    and exists (
      select 1 from public.matches as matched
      where matched.id = messages.match_id
        and auth.uid() in (matched.user1_id, matched.user2_id)
    )
  ) with check (
    receiver_id = auth.uid()
    and exists (
      select 1 from public.matches as matched
      where matched.id = messages.match_id
        and auth.uid() in (matched.user1_id, matched.user2_id)
    )
  );

drop policy if exists passes_owner_all on public.passes;
create policy passes_owner_all on public.passes
  for all to authenticated using (passer_id = auth.uid())
  with check (passer_id = auth.uid() and passer_id <> passed_id);
drop policy if exists blocks_owner_all on public.blocks;
create policy blocks_owner_all on public.blocks
  for all to authenticated using (blocker_id = auth.uid())
  with check (blocker_id = auth.uid() and blocker_id <> blocked_id);
drop policy if exists reports_reporter_read on public.reports;
create policy reports_reporter_read on public.reports
  for select to authenticated using (reporter_id = auth.uid());
drop policy if exists reports_reporter_insert on public.reports;
create policy reports_reporter_insert on public.reports
  for insert to authenticated with check (reporter_id = auth.uid() and reporter_id <> reported_id);

commit;

-- Before adding NOT NULL to messages.receiver_id, confirm this returns zero:
-- select count(*) from public.messages where receiver_id is null;
