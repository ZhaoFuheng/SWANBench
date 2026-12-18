WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT DISTINCT
  SUBSTRING(s.CDSCode, 1, 14) AS CDSCode,
  s.School
FROM s
WHERE
  (
    s.Zip LIKE '952%' OR s.Zip LIKE '953%'
  )
  AND {{LLMMap('Is this a continuation high school?', s.school_address)}} = TRUE
  AND s.StatusType = 'Active'
  AND s.MailState = 'CA'
  AND {{LLMMap('Is the school located in San Joaquin County, California?', s.school_address)}} = TRUE
LIMIT 5
