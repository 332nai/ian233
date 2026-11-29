-- 评论第二版：只打星也能提交，昵称和文字都可以不填；登录后评分和评论跟着账号，同一家店每个账号一条（再提交就是修改）。
-- 在 Supabase 的 SQL Editor 里整段运行一次（可重复运行）。

alter table public.reviews add column if not exists user_id uuid references auth.users(id) on delete set null;
alter table public.reviews alter column name drop not null;
alter table public.reviews alter column body drop not null;
create unique index if not exists reviews_user_rid on public.reviews (user_id, rid) where user_id is not null;

-- 提交：星级必填；有文字的评论等站长看过再公开，只打星的直接计入评分
create or replace function public.review_submit(p_rid int, p_name text, p_stars int, p_body text, p_dev text) returns text
language plpgsql security definer set search_path = public as $$
declare n text := left(btrim(coalesce(p_name, '')), 20); b text := left(btrim(coalesce(p_body, '')), 500);
        u uuid := auth.uid(); st text;
begin
  if p_rid is null or p_stars is null or p_stars < 1 or p_stars > 5 then return 'bad'; end if;
  st := case when b = '' then 'ok' else 'pending' end;
  if u is not null then
    if (select count(*) from reviews where user_id = u and created_at > now() - interval '1 day') >= 30 then return 'limit'; end if;
    insert into reviews (rid, name, stars, body, dev, user_id, status)
    values (p_rid, nullif(n, ''), p_stars, nullif(b, ''), left(p_dev, 64), u, st)
    on conflict (user_id, rid) where user_id is not null do update
      set stars = excluded.stars, name = excluded.name, body = excluded.body,
          status = case when coalesce(reviews.body, '') = coalesce(excluded.body, '') and reviews.status = 'ok' then 'ok' else excluded.status end,
          created_at = now();
    return 'ok';
  end if;
  if (select count(*) from reviews where dev = left(p_dev, 64) and created_at > now() - interval '1 day') >= 8 then return 'limit'; end if;
  if (select count(*) from reviews where status = 'pending') >= 300 then return 'busy'; end if;
  insert into reviews (rid, name, stars, body, dev, status) values (p_rid, nullif(n, ''), p_stars, nullif(b, ''), left(p_dev, 64), st);
  return 'ok';
end $$;
revoke all on function public.review_submit(int, text, int, text, text) from public;
grant execute on function public.review_submit(int, text, int, text, text) to anon, authenticated;

-- 读取：公开的评分和评论（没填昵称的显示为网友）
drop function if exists public.reviews_for(int);
create or replace function public.reviews_for(p_rid int) returns table (name text, stars int, body text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select coalesce(nullif(name, ''), '网友'), stars, body, created_at from reviews
  where rid = p_rid and status = 'ok' order by (body is null), created_at desc limit 80
$$;
revoke all on function public.reviews_for(int) from public;
grant execute on function public.reviews_for(int) to anon, authenticated;

-- 我的评分和评论（登录后）
create or replace function public.my_reviews() returns table (rid int, stars int, body text, name text, status text, created_at timestamptz)
language sql stable security definer set search_path = public as $$
  select rid, stars, body, name, status, created_at from reviews where user_id = auth.uid() order by created_at desc
$$;
revoke all on function public.my_reviews() from public;
grant execute on function public.my_reviews() to authenticated;
