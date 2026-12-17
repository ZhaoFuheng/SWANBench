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
  s.School,
  s.Phone
FROM f
INNER JOIN s
  ON f.CDSCode = s.CDSCode
WHERE
  s.OpenDate > '2012-01-01' AND {{LLMMap('Is this a charter school?', f.school_district)}} = TRUE AND {{LLMMap('Is this school a directly funded charter school?', f.school_district)}} = TRUE AND {{LLMMap('Is the school located in Fresno County, California?', s.school_address)}} = TRUE
