WITH f AS (
  SELECT
    *,
    'School: ' || "School Name" || '; District: ' || "District Name" AS school_district
  FROM frpm
)
SELECT DISTINCT
  f."School Name",
  T2.AdmEmail1,
  CASE WHEN f."Enrollment (K-12)" < 300 THEN {{LLMMap('Is this a charter school?', f.school_district, options=('Yes', 'No'), return_type='str')}} END AS is_charter
FROM f
INNER JOIN schools AS T2
  ON f.CDSCode = T2.CDSCode
WHERE
  f."District Name" = 'Stockton Unified'
