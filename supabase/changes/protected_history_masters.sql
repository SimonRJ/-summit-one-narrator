-- Private finishing records only. The application receives no direct access.
create table if not exists public.protected_history_masters (
  film text not null,
  edition text not null,
  sha text not null,
  master text not null unique check (master ~ '^[0-9a-f]{64}$'),
  frames integer not null check (frames between 300 and 1800),
  cues jsonb not null check (jsonb_typeof(cues)='array' and jsonb_array_length(cues) between 4 and 8),
  sheet bytea not null check (octet_length(sheet) between 1000 and 250000),
  peak numeric not null check (peak between 0.20 and 1),
  levelled boolean not null,
  created_at timestamptz not null default now(),
  primary key (film,edition,sha),
  foreign key (film,edition,sha) references public.protected_history_renders(film,edition,sha)
);
alter table public.protected_history_masters enable row level security;
revoke all on public.protected_history_masters from public,anon,authenticated;
grant select,insert on public.protected_history_masters to service_role;
