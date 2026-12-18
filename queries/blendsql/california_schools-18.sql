WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT DISTINCT
  s.School,
  {{LLMMap('What is the website address of the school? Answer with the value only, without any other words.', s.school_address, return_type='str')}} AS Website
FROM satscores AS T1
INNER JOIN s
  ON T1.cds = s.CDSCode
WHERE
  T1.NumTstTakr BETWEEN 150 AND 200 AND (
    {{LLMMap('Is the school located in Los Angeles County, California?', s.school_address)}} = TRUE OR {{LLMMap('Is this a magnet school, or does it offer a magnet program?', s.school_address)}} = TRUE
  )
