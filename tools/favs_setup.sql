-- 我的清单: favourite places per account. Run once in Supabase SQL Editor.
create table if not exists public.favs (
  user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
  place_id int not null,
  created_at timestamptz not null default now(),
  primary key (user_id, place_id)
);
alter table public.favs enable row level security;
drop policy if exists favs_read on public.favs;
drop policy if exists favs_add on public.favs;
drop policy if exists favs_edit on public.favs;
drop policy if exists favs_del on public.favs;
create policy favs_read on public.favs for select to authenticated using (user_id = auth.uid());
create policy favs_add on public.favs for insert to authenticated with check (user_id = auth.uid());
create policy favs_edit on public.favs for update to authenticated using (user_id = auth.uid()) with check (user_id = auth.uid());
create policy favs_del on public.favs for delete to authenticated using (user_id = auth.uid());
grant select, insert, update, delete on public.favs to authenticated;
-- 看看大家最爱收藏哪些店：select place_id, count(*) from favs group by 1 order by 2 desc limit 20;
