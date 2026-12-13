-- Short excerpts for listening where automatic number recognition is ambiguous.
create table public.protected_history_listening (
 film text not null,
 edition text not null,
 sha text not null,
 start_ms integer not null check(start_ms between 0 and 59000),
 sample bytea not null check(octet_length(sample) between 2400 and 288000),
 created_at timestamptz not null default now(),
 primary key (film,edition,sha,start_ms),
 foreign key (film,edition,sha) references public.protected_history_renders(film,edition,sha)
);
alter table public.protected_history_listening enable row level security;
revoke all on public.protected_history_listening from public,anon,authenticated,service_role;
grant select,insert on public.protected_history_listening to service_role;
