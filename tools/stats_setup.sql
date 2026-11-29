-- 悉尼小报 访问统计：在 Supabase 的 SQL Editor 里整段运行一次（可重复运行）
-- 不存 IP、不用 cookie：每台设备一个随机编号（存在浏览器里），只记录页面和几个动作。
create table if not exists public.hits (
  id bigserial primary key,
  at timestamptz not null default now(),
  ev text not null,          -- view 打开页面 / shop 看一家店 / ask 问饭搭子 / share 分享 / cat 点类别
  path text,                 -- 页面，例如 /eat/ 或 /eat/app/#map
  x text,                    -- 附加：店的 id、类别等
  ref text,                  -- 从哪个网站来的（只记域名）
  dev text                   -- 设备随机编号
);
create index if not exists hits_at on public.hits (at);
alter table public.hits enable row level security;
drop policy if exists "hits admin read" on public.hits;
create policy "hits admin read" on public.hits for select to authenticated using (public.is_admin());
grant select on public.hits to authenticated;

-- 写入只走这个函数：限制长度，一天最多 50000 条，防止被刷爆
create or replace function public.hit(p_ev text, p_path text, p_x text, p_ref text, p_dev text) returns void
language plpgsql security definer set search_path = public as $$
begin
  if p_ev is null or p_ev !~ '^[a-z]{2,12}$' then return; end if;
  if (select count(*) from hits where at > now() - interval '1 day') >= 50000 then return; end if;
  insert into hits (ev, path, x, ref, dev) values (p_ev, left(p_path, 120), left(p_x, 60), left(p_ref, 80), left(p_dev, 40));
end $$;
revoke all on function public.hit(text, text, text, text, text) from public;
grant execute on function public.hit(text, text, text, text, text) to anon, authenticated;

-- 看板用的汇总，只有管理员能调用
create or replace function public.stats(p_days int default 14) returns json
language plpgsql stable security definer set search_path = public as $$
declare since timestamptz := now() - make_interval(days => greatest(1, least(p_days, 90))); r json;
begin
  if not public.is_admin() then raise exception 'admin only'; end if;
  select json_build_object(
    'daily', (select coalesce(json_agg(t order by t.d), '[]') from (
        select (at at time zone 'Australia/Sydney')::date as d, count(*) filter (where ev = 'view') as views,
               count(distinct dev) as people, count(*) filter (where ev = 'shop') as shops, count(*) filter (where ev = 'ask') as asks
        from hits where at > since group by 1) t),
    'pages', (select coalesce(json_agg(t), '[]') from (select path, count(*) as n from hits where at > since and ev = 'view' group by 1 order by 2 desc limit 15) t),
    'shops', (select coalesce(json_agg(t), '[]') from (select x, count(*) as n from hits where at > since and ev = 'shop' group by 1 order by 2 desc limit 15) t),
    'refs', (select coalesce(json_agg(t), '[]') from (select coalesce(nullif(ref, ''), '直接打开') as ref, count(distinct dev) as n from hits where at > since and ev = 'view' group by 1 order by 2 desc limit 10) t),
    'events', (select coalesce(json_agg(t), '[]') from (select ev, count(*) as n, count(distinct dev) as people from hits where at > since group by 1 order by 2 desc) t),
    'total', (select json_build_object('views', count(*) filter (where ev = 'view'), 'people', count(distinct dev)) from hits where at > since)
  ) into r;
  return r;
end $$;
revoke all on function public.stats(int) from public;
grant execute on function public.stats(int) to authenticated;

-- 清理：只保留一年
-- delete from hits where at < now() - interval '365 days';
