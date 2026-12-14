-- Run as the author only. The resulting JSON is private and must stay outside the site.
-- Do not include scripts, answer keys, signed URLs or storage credentials.
with edits as (
  select film as id,master as sha256,source_status as status
  from summit_editorial.history_review
  where source_status in ('exact_text','no_upper_primary','excluded_variant','figure_proof_needed','wording_proof_needed')
  union all
  select a.film_id,a.approved_export,'original'
  from public.protected_animation_boards a
  join storage.objects o on o.bucket_id='summit-one-challenge-review'
   and o.name=a.film_id||'/'||a.approved_export||'.mp4' and not coalesce(o.is_delete_marker,false)
)
select jsonb_agg(to_jsonb(edits) order by id) as private_index
from edits
having count(*)=183 and count(distinct id)=183 and count(distinct sha256)=183;
