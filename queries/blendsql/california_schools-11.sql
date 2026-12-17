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
  T1.sname,
  {{LLMMap('What is the charter funding type of the school?', f.school_district, options=('Directly funded', 'Locally funded'), return_type='str')}} AS FundingType
FROM satscores AS T1
INNER JOIN s
  ON T1.cds = s.CDSCode
INNER JOIN f
  ON f.CDSCode = s.CDSCode
WHERE
  T1.AvgScrMath > 400 AND {{LLMMap('Is this a charter school?', f.school_district)}} = TRUE AND {{LLMMap('Is this a magnet school, or does it offer a magnet program?', s.school_address, options=('Yes', 'No'), return_type='str')}} = 'No' AND {{LLMMap('Is the school located in Riverside County, California?', s.school_address)}} = TRUE
