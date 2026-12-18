WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT
  CAST(COUNT(DISTINCT SUBSTRING(s.CDSCode, 1, 14)) AS REAL) / 12
FROM s
WHERE
  s.DOC = '56' AND {{LLMMap('Is the school located in Los Angeles County, California?', s.school_address)}} = TRUE AND SUBSTRING(s.OpenDate, 1, 4) = '2004'
