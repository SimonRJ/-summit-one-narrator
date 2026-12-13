-- Technical listening evidence. No APIs for students and no editorial status changes.
create table public.protected_history_sound_checks (
  film text not null, edition text not null, sha text not null,
  engine text not null check(length(engine) between 1 and 80),
  timings jsonb not null check(jsonb_typeof(timings)='array' and jsonb_array_length(timings) between 1 and 250),
  levels jsonb not null check(jsonb_typeof(levels)='array' and jsonb_array_length(levels) = 5),
  created_at timestamptz default now() not null,
  primary key(film,edition,sha,engine),
  foreign key(film,edition,sha) references public.protected_history_renders(film,edition,sha)
);
alter table public.protected_history_sound_checks enable row level security;
revoke all on public.protected_history_sound_checks from public,anon,authenticated,service_role;
grant select,insert on public.protected_history_sound_checks to service_role;
