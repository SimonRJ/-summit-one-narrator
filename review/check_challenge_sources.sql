-- Author-only, read-only. Use the reviewed locator, never the raw label, for candidates.
-- Neither an exact text match nor any other result here is a release decision.
select source_status, count(*) as items,
       count(*) filter (where disposition='transposed') as corrected_numbers,
       count(candidate_number) as upper_primary_candidates,
       count(*) filter (where source_status not in
         ('no_upper_primary','excluded_variant','exact_text','figure_proof_needed','wording_proof_needed')) as unresolved
from summit_editorial.history_review
group by source_status order by source_status;
