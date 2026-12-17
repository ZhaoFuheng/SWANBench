WITH race_data AS (
  SELECT
    *,
    CAST(races.year AS TEXT) || ' ' || races.name AS race
  FROM races
)
SELECT DISTINCT
  race_data.name,
  {{LLMMap('What is the English Wikipedia URL of this Formula 1 race? Answer with the value only, without any other words.', race_data.race, return_type='str')}} AS url
FROM race_data
WHERE
  race_data.year = 2017
