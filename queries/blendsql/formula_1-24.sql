WITH race_data AS (
  SELECT
    *,
    CAST(races.year AS TEXT) || ' ' || races.name AS race
  FROM races
)
SELECT
  race_data.name,
  {{LLMMap('On what date was this Formula 1 race held? Answer with the date only, in YYYY-MM-DD format.', race_data.race, return_type='str')}} AS date
FROM race_data
WHERE
  race_data.year < 2000
  AND race_data.raceId IN (
    SELECT
      results.raceId
    FROM results
  )
ORDER BY
  race_data.year DESC,
  race_data.round DESC
LIMIT 5
