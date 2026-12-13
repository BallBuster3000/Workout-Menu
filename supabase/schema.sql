-- Workout Menu: database for sign-in and sync.
-- Run once in the Supabase dashboard: SQL Editor, New query, paste this file, Run.
-- Each person has one row holding their whole app data. Row level security means a
-- signed-in person can read and change only their own row; the public key alone reads nothing.

create table if not exists public.app_state (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  data       jsonb       not null,
  rev        bigint      not null default 1,
  updated_at timestamptz not null default now()
);

alter table public.app_state enable row level security;

drop policy if exists "read own data"   on public.app_state;
drop policy if exists "add own data"    on public.app_state;
drop policy if exists "change own data" on public.app_state;
drop policy if exists "delete own data" on public.app_state;

create policy "read own data"   on public.app_state for select to authenticated using (auth.uid() = user_id);
create policy "add own data"    on public.app_state for insert to authenticated with check (auth.uid() = user_id);
create policy "change own data" on public.app_state for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);
create policy "delete own data" on public.app_state for delete to authenticated using (auth.uid() = user_id);

-- Signed-in people may use the table (row level security above still limits them to their own row).
-- Said explicitly so it works even when the project does not expose new tables automatically.
revoke all on public.app_state from anon;
grant select, insert, update, delete on public.app_state to authenticated;

-- Keeps a person's data at a sensible size (5 MB); a normal history is well under 1 MB.
alter table public.app_state drop constraint if exists app_state_size;
alter table public.app_state add constraint app_state_size check (pg_column_size(data) < 5000000);

-- "Delete my account" in the app: removes the sign-in and, through the cascade, the data row.
-- App stores require that an account can be deleted from inside the app.
create or replace function public.delete_my_account()
returns void
language sql
security definer
set search_path = ''
as $$
  delete from auth.users where id = auth.uid();
$$;

revoke all on function public.delete_my_account() from public, anon;
grant execute on function public.delete_my_account() to authenticated;
