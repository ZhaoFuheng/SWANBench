WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT DISTINCT
  SUBSTRING(s.CDSCode, 1, 14) AS CDSCode,
  s.School,
  {{LLMMap('What is the website address of the school? Answer with the value only, without any other words.', s.school_address, return_type='str')}} AS Website
FROM s
WHERE
  s.CDSCode IN (
    SELECT
      T1.CDSCode
    FROM frpm AS T1
    WHERE
      T1."Free Meal Count (Ages 5-17)" BETWEEN 700 AND 1000
  )
  AND {{LLMMap('Is the school located in Los Angeles County, California?', s.school_address)}} = TRUE
LIMIT 5
