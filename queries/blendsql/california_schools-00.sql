WITH f AS (
  SELECT
    *,
    'School: ' || "School Name" || '; District: ' || "District Name" AS school_district
  FROM frpm
), continuation AS (
  SELECT DISTINCT
    SUBSTRING(f.CDSCode, 1, 14) AS cds,
    f."School Name",
    CAST(f."Free Meal Count (Ages 5-17)" AS REAL) / f."Enrollment (Ages 5-17)" AS free_rate
  FROM f
  WHERE
    f."Enrollment (K-12)" < 100
    AND f."Enrollment (Ages 5-17)" > 0
    AND NOT f."Free Meal Count (Ages 5-17)" IS NULL
    AND {{LLMMap('What is the educational option type of the school?', f.school_district, options=('Alternative School of Choice', 'Community Day School', 'Continuation School', 'County Community School', 'District Special Education Consortia School', 'Home and Hospital', 'Juvenile Court School', 'Opportunity School', 'Special Education School', 'State Special School', 'Traditional'), return_type='str')}} = 'Continuation School'
)
SELECT
  continuation."School Name",
  continuation.free_rate
FROM continuation
ORDER BY
  continuation.free_rate NULLS LAST,
  continuation."School Name" NULLS LAST,
  continuation.cds NULLS LAST
LIMIT 10
