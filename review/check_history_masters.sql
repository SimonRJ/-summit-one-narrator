-- Aggregate verification of the selected private editions. Returns no questions or answers.
with entries as (
 select c.film,c.guide,r.seconds,m.cues,m.frames,m.levelled,m.peak,m.master,coalesce((o.metadata->>'size')::bigint,0) as bytes
 from public.protected_history_cuts c
 join public.protected_history_renders r using(film,edition)
 join public.protected_history_masters m using(film,edition,sha)
 left join storage.objects o on o.bucket_id='summit-one-challenge-review' and o.name=c.film||'/'||m.master||'.mp4' and not coalesce(o.is_delete_marker,false) 
 where c.selected
), raw as (select film,guide,frames,idx, (p->>0)::int as scene,(p->>1)::int as first,(p->>2)::int as last,
  (select string_agg(line,' ' order by i) from jsonb_array_elements_text(p->3) with ordinality as u(line,i)) as words
from entries cross join lateral jsonb_array_elements(cues) with ordinality as t(p,idx)),
timing as (select *,lag(last,1,0) over(partition by film order by idx) as prior from raw),
parts as (select film,scene,string_agg(words,' ' order by idx) as transcript,min(guide->'speech'->>scene) as spoken 
from timing group by 1,2),
checked as (select film,max(last)=max(frames) and bool_and(first=prior and last>first) as good,min(last-first) as briefest,max(length(words)*30.0/(last-first)) as cps from timing group by 1)
select count(*) as current,count(distinct master) as distinct_movies,count(*)filter(where good and abs(frames-30*seconds)<.1 and bytes>10000) as timing_and_file,
count(*) filter(where levelled) as levelled, max(peak) as maximum,min(briefest) as minimum_frames,round(max(cps),2) as highest_cps,sum(frames) as frames,round(sum(seconds),2) as total_time,round(min(seconds),2) as shortest,round(max(seconds),2) as longest,sum(jsonb_array_length(cues)) as cards,
(select count(*) from parts) as scenes,(select count(*) from parts where transcript is distinct from spoken) as text_mismatches
from entries join checked using(film);
