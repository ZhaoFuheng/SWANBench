WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT
  CAST(COUNT(DISTINCT CASE WHEN s.DOC = '54' THEN SUBSTRING(s.CDSCode, 1, 14) END) AS REAL) / NULLIF(COUNT(DISTINCT CASE WHEN s.DOC = '56' THEN SUBSTRING(s.CDSCode, 1, 14) END), 0)
FROM satscores AS D
INNER JOIN s
  ON s.District = D.dname
WHERE
  SUBSTRING(s.Zip, 1, 3) IN ('926', '927', '928')
  AND D.rtype = 'D'
  AND {{LLMMap('Is this California school district in Orange County?', D.dname)}} = TRUE
  AND {{LLMMap('Is this a public high school?', s.school_address)}} = TRUE
  AND s.DOC IN ('54', '56')
