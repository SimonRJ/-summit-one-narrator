-- Original protected film queue against the frozen exam catalogue.
-- Labels are leads only. No mappings are approved, and no stems, keys or learner data are returned.
with candidates as (
  select p.id,regexp_match(p.source_label,'([0-9]{4}) Upper Primary Q([0-9]+)') as loc
  from public.content_problems p where p.source_type='authentic_amc'
), match_types as (
  select k.id,case
    when k.loc is null then 'No Upper Primary source label'
    when q.question_type is distinct from 'integer' then 'Check paper identity and response type'
    when (q.answer#>>'{}') is distinct from (p.answer#>>'{}') then 'Check answer representation and source'
    when public.protected_exam_text_matches(jsonb_build_object(
       'question_type',q.question_type,'correct_answer',q.answer,'choices',q.choices,'image_ref',q.image_ref,
       'figure_svg',q.figure_svg,'stem',q.stem),p) then 'Text match awaiting review'
    when coalesce(btrim(q.image_ref),'')<>'' or coalesce(btrim(q.figure_svg),'')<>'' then 'Check original image and identity'
    else 'Check prompt identity' end as next_check
  from candidates k join public.content_problems p using(id)
  left join public.exam_catalog e on e.source_type='authentic_amc_past_paper' and e.year=k.loc[1]::int
  left join public.exam_questions q on q.exam_id=e.id and q.question_number=k.loc[2]::int
) select next_check,count(distinct id) as items from match_types group by 1 order by 1;
