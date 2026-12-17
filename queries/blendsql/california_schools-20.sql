WITH s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT DISTINCT
  s.School,
  T1.AvgScrRead,
  CASE WHEN s.Virtual = 'N' THEN {{LLMMap('Is this a magnet school, or does it offer a magnet program?', s.school_address, options=('Yes', 'No'), return_type='str')}} END AS is_magnet
FROM satscores AS T1
INNER JOIN s
  ON T1.cds = s.CDSCode
WHERE
  T1.AvgScrRead >= 600
