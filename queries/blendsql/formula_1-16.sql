WITH race_data AS (
  SELECT
    *,
    CAST(races.year AS TEXT) || ' ' || races.name AS race
  FROM races
), may_races AS (
  SELECT
    race_data.raceId AS raceId
  FROM race_data
  WHERE
    {{LLMMap('Was this Formula 1 race held in May?', race_data.race)}} = TRUE AND race_data.year = 1983
)
SELECT
  CAST(CAST(COUNT(
    DISTINCT CASE
      WHEN NOT results.time IS NULL
      THEN drivers.forename || '|' || drivers.surname || '|' || CAST(results.raceId AS TEXT)
    END
  ) AS REAL) * 100 AS REAL) / COUNT(
    DISTINCT drivers.forename || '|' || drivers.surname || '|' || CAST(results.raceId AS TEXT)
  )
FROM may_races
INNER JOIN results
  ON results.raceId = may_races.raceId
INNER JOIN drivers
  ON drivers.driverId = results.driverId
