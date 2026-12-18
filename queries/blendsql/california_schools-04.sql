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
SELECT DISTINCT
  s.School
FROM satscores AS T1
INNER JOIN s
  ON T1.cds = s.CDSCode
INNER JOIN f
  ON f.CDSCode = s.CDSCode
WHERE
  T1.NumTstTakr > 300
  AND (
    {{LLMMap('Is this a magnet school, or does it offer a magnet program?', s.school_address)}} = TRUE OR (
      {{LLMMap('Is this a charter school?', f.school_district)}} = TRUE AND {{LLMMap('Is the school located in San Diego County, California?', s.school_address)}} = TRUE
    )
  )
