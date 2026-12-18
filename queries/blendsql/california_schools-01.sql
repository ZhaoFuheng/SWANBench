WITH f AS (
  SELECT
    *,
    'School: ' || "School Name" || '; District: ' || "District Name" AS school_district
  FROM frpm
)
SELECT DISTINCT
  SUBSTRING(f.CDSCode, 1, 14) AS CDSCode,
  f."School Name"
FROM f
WHERE
  f."District Name" = 'Chula Vista Elementary' AND {{LLMMap('Is this a charter school?', f.school_district)}} = TRUE
LIMIT 5
