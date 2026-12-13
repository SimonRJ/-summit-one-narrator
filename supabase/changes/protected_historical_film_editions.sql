-- Only the author can stage or approve a new historical edition.
create table public.protected_history_cuts (
  film text not null check(film ~ '^A[0-9]{3}$'),
  source_sha text not null check(source_sha ~ '^[a-f0-9]{64}$'),
  guide jsonb not null check(jsonb_array_length(guide->'scenes')=4 and jsonb_array_length(guide->'speech')=4),
  edition text not null check(edition=encode(sha256(convert_to(guide::text,'UTF8')),'hex')),
  selected boolean not null default true,
  primary key(film,edition)
);
create unique index one_working_cut on public.protected_history_cuts(film) where selected;
create table public.protected_history_renders (
  film text not null,
  edition text not null,
  sha text not null check(sha ~ '^[a-f0-9]{64}$'),
  seconds numeric not null check(seconds>10 and seconds<=60),
  sound_sha text not null check(sound_sha ~ '^[a-f0-9]{64}$'),
  sheet bytea not null check(octet_length(sheet) between 1000 and 250000),
  created_at timestamptz default now() not null,
  primary key(film,edition,sha),
  foreign key(film,edition) references public.protected_history_cuts(film,edition)
);
alter table public.protected_history_cuts enable row level security;
alter table public.protected_history_renders enable row level security;
revoke all on public.protected_history_cuts,public.protected_history_renders from public,anon,authenticated,service_role;
grant select,insert on public.protected_history_renders to service_role;
create function public.read_history_cut(code text)
returns table(film text,edition text,guide jsonb) language sql stable security definer set search_path='' as $$
 select b.film,b.edition,b.guide from public.protected_history_cuts b
 join public.content_problems p on p.id=b.film and p.source_type='authentic_amc'
 where b.selected and b.film=code and b.source_sha=public.protected_challenge_source_sha(p);
$$;
revoke all on function public.read_history_cut(text) from public,anon,authenticated;
grant execute on function public.read_history_cut(text) to service_role;