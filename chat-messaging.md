# Chat Messaging

## API

- `GET /matches` returns each active match with `other_user`, `last_message`, `last_message_at`, and `unread_count`.
- `GET /matches/{match_id}/messages?limit=50&offset=0` returns the newest page in chronological order. `offset` skips messages from the newest end, so the next older page uses the previous offset plus the number of items returned.
- `POST /matches/{match_id}/messages` accepts `{ "content": "..." }`. The API derives sender and receiver from the authenticated user and match participants. Content is trimmed and limited to 2,000 characters.
- `PATCH /matches/{match_id}/messages/read` marks only messages addressed to the authenticated user as read.

The legacy `/chat/messages` routes remain available for existing clients. New clients should use the match-scoped routes above. Mobile refreshes open conversations every five seconds; this is the MVP delivery mechanism and does not require WebSocket infrastructure.

## CSV Persistence

CSV is suitable only for local development and tests. Message creation and read updates are protected by a process-local lock, but that lock does not coordinate multiple backend worker processes or multiple machines. CSV rewrites can also contend with external tools. Run one backend process against a local data directory; use Supabase or another transactional database for concurrent or production traffic.

Older CSV message rows without `receiver_id` are interpreted using their sender and match participants. New writes include `receiver_id`, `updated_at`, `is_read`, and `read_at`.

## Supabase Preparation

The read-only audit of the configured Supabase project on 2026-12-26 found that `public.messages.receiver_id` is missing. The reviewed but unapplied migration at [20261226_supabase_release_readiness.sql](backend/migrations/20261226_supabase_release_readiness.sql) includes the message columns and related policies. See [supabase-readiness.md](supabase-readiness.md) for the other confirmed mismatches and current deployment status.

Before relying on the complete chat flow with `USE_SUPABASE=true`, review and apply the release readiness migration to a staging project first. The following SQL documents the message receiver backfill steps separately (adjust SQL types only if the existing IDs use a different type):

```sql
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
```

Check for orphaned messages before enforcing `receiver_id` as non-null:

```sql
select count(*)
from public.messages
where receiver_id is null;
```

Resolve any remaining rows deliberately, then apply `alter table public.messages alter column receiver_id set not null;`. Add indexes for `(match_id, created_at desc)` and `(match_id, receiver_id, is_read)` for history and unread lookups. Keep participant authorization in the API and configure participant-only Supabase RLS policies before exposing direct database access to clients. Never place a service-role key in the mobile app.

To prepare for a future Supabase Realtime subscriber, add the table to the existing publication if it is not already present:

```sql
do $$
begin
  alter publication supabase_realtime add table public.messages;
exception
  when duplicate_object then null;
end;
$$;
```

The current app continues to poll the FastAPI endpoints. Realtime delivery, RLS policy correctness, and migration execution must be verified against the actual Supabase project before external testing.
