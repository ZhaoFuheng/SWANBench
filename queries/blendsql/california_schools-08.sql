WITH f AS (
  SELECT
    *,
    'School: ' || "School Name" || '; District: ' || "District Name" AS school_district
  FROM frpm
), s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT
  COUNT(DISTINCT SUBSTRING(s.CDSCode, 1, 14))
FROM s
INNER JOIN satscores AS T2
  ON s.CDSCode = T2.cds
INNER JOIN f
  ON s.CDSCode = f.CDSCode
WHERE
  T2.NumTstTakr BETWEEN 100 AND 250
  AND {{LLMMap('Is this a magnet school, or does it offer a magnet program?', s.school_address, options=('Yes', 'No'), return_type='str')}} = 'No'
  AND {{LLMMap('Is this a charter school?', f.school_district)}} = TRUE
  AND {{LLMMap('Is this school a directly funded charter school?', f.school_district)}} = TRUE
  AND {{LLMMap('Is the school located in Los Angeles County, California?', s.school_address)}} = TRUE
