-- 悉尼吃喝 专业版：在 Supabase 的 SQL Editor 里整段运行一次（可重复运行）
-- 每个账号一行订阅记录。pro 函数（service role）写；用户自己只能读自己的那一行。
create table if not exists public.subs (
  user_id uuid primary key references auth.users(id) on delete cascade,
  email text,
  customer_id text,             -- Stripe customer
  sub_id text,                  -- Stripe subscription
  status text,                  -- active / trialing / past_due / canceled ...
  period_end timestamptz,       -- 这一期到哪天
  updated_at timestamptz not null default now()
);
alter table public.subs enable row level security;
drop policy if exists "subs read own" on public.subs;
drop policy if exists "subs admin" on public.subs;
create policy "subs read own" on public.subs for select to authenticated using (user_id = auth.uid());
create policy "subs admin" on public.subs for select to authenticated using (public.is_admin());
grant select on public.subs to authenticated;

-- 常用：
-- 看订阅：select email, status, period_end from subs order by updated_at desc;
