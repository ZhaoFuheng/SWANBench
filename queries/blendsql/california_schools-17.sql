WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
), ranked AS (
  SELECT DISTINCT
    SUBSTRING(s.CDSCode, 1, 14) AS cds,
    s.Street,
    s.Zip,
    s.State,
    s.school_address,
    CAST(T1.NumGE1500 AS REAL) / T1.NumTstTakr AS excellence_rate
  FROM satscores AS T1
  INNER JOIN s
    ON T1.cds = s.CDSCode
  WHERE
    T1.NumTstTakr >= 100 AND NOT T1.NumGE1500 IS NULL
)
SELECT
  ranked.Street,
  {{LLMMap('In which city is the school located? Answer with the value only, without any other words.', ranked.school_address, return_type='str')}} AS City,
  ranked.Zip,
  ranked.State
FROM ranked
ORDER BY
  ranked.excellence_rate NULLS LAST,
  ranked.cds NULLS LAST
LIMIT 10
