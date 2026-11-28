-- 悉尼吃喝 Pro：在 Supabase 的 SQL Editor 里整段运行一次（可重复运行）
-- 解锁码和设备。只有 pro 函数（service role）能读写；管理员能在后台看。
create table if not exists public.pro_codes (
  code text primary key,                 -- EAT-XXXX-XXXX
  session_id text unique,                -- Stripe checkout session，同一笔付款只发一个码
  email text,                            -- 付款邮箱，用来找回
  note text,                             -- owner = 站长自己的码
  revoked boolean not null default false,
  created_at timestamptz not null default now()
);
create table if not exists public.pro_devices (
  code text not null references public.pro_codes(code) on delete cascade,
  dev text not null,
  first_at timestamptz not null default now(),
  last_at timestamptz not null default now(),
  primary key (code, dev)
);
alter table public.pro_codes enable row level security;
alter table public.pro_devices enable row level security;
drop policy if exists "pro codes admin" on public.pro_codes;
drop policy if exists "pro devices admin" on public.pro_devices;
create policy "pro codes admin" on public.pro_codes for all to authenticated using (public.is_admin()) with check (public.is_admin());
create policy "pro devices admin" on public.pro_devices for all to authenticated using (public.is_admin()) with check (public.is_admin());
grant select, insert, update, delete on public.pro_codes, public.pro_devices to authenticated;

-- 常用：
-- 看最近的付款：select code, email, created_at from pro_codes order by created_at desc limit 20;
-- 用户忘了码，按邮箱找：select code from pro_codes where email ilike '%someone%';
-- 停用一个码：update pro_codes set revoked = true where code = 'EAT-XXXX-XXXX';
-- 用户换了手机，清掉设备让他重新绑定：delete from pro_devices where code = 'EAT-XXXX-XXXX';
