-- Authorised production boards. There is no browser access to the source files.
create table public.protected_animation_boards (
  film_id text primary key check (film_id ~ '^(K[0-9]{3}|N[1-4][.](26|27|28|29|30))$'),
  script_sha text not null check (script_sha ~ '^[0-9a-f]{64}$'),
  frames jsonb not null check (jsonb_array_length(frames) between 4 and 5),
  edition text not null check (edition ~ '^[0-9a-f]{64}$'),
  approved_export text check (approved_export ~ '^[0-9a-f]{64}$')
);
create table public.protected_animation_proofs (
  film_id text references public.protected_animation_boards(film_id),
  edition text not null check (edition ~ '^[0-9a-f]{64}$'),
  sha text not null check (sha ~ '^[0-9a-f]{64}$'),
  duration numeric not null check (duration between 10 and 60),
  preview bytea not null check (octet_length(preview) between 5000 and 200000),
  created_at timestamptz not null default now(),
  primary key (film_id,edition,sha)
);
alter table public.protected_animation_boards enable row level security;
alter table public.protected_animation_proofs enable row level security;
revoke all on public.protected_animation_boards,public.protected_animation_proofs from public, anon, authenticated, service_role;
grant select on public.protected_animation_boards to service_role;
grant select,insert on public.protected_animation_proofs to service_role;
-- Only return one pre-recorded scene of a specifically staged, unchanged original.
create function public.studio_animation_scene(p_film text,p_scene int)
returns table (recording text, digest text, speech text, seconds numeric)
language sql stable security definer set search_path = '' as $$
 select encode(n.audio_flac,'base64'), n.audio_sha256,n.narration,
        (n.voice_evidence->>'duration_seconds')::numeric
 from public.protected_animation_boards b
 join public.content_problems p on p.id=b.film_id and p.source_type='original_authored'
 join public.protected_narration_work n on n.source_problem_id=p.id
 where b.film_id=p_film and n.scene_number=p_scene and p_scene between 1 and jsonb_array_length(b.frames)
 and b.script_sha=encode(sha256(convert_to(p.spoken_script,'UTF8')),'hex')
 and p.spoken_script=(select string_agg(w.narration,' ' order by w.scene_number)
       from public.protected_narration_work w where w.source_problem_id=b.film_id)
 and n.narration_sha256=encode(sha256(convert_to(n.narration,'UTF8')),'hex')
 and n.voice_evidence->>'narration_sha256'=n.narration_sha256
 and n.voice_evidence->>'reference_sha256'='0f3304a393ee504e9fa22537267ac03f150569a5fab0859616f261d009513362'
 and n.voice_evidence->>'model_revision'='7936080b41163874f38610f46f438e2c0757f9fd'
 and n.voice_evidence->>'natural_speed'='true' and n.voice_evidence->>'sample_rate_hz'='48000';
$$;
revoke all on function public.studio_animation_scene(text,int) from public,anon,authenticated;
grant execute on function public.studio_animation_scene(text,int) to service_role;
