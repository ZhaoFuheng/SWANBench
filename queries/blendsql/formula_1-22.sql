WITH driver_data AS (
  SELECT
    *,
    drivers.forename || ' ' || drivers.surname AS driver
  FROM drivers
)
SELECT
  driver_data.forename,
  driver_data.surname,
  CAST(results.fastestLapSpeed AS REAL) AS speed
FROM results
INNER JOIN races
  ON races.raceId = results.raceId
INNER JOIN driver_data
  ON driver_data.driverId = results.driverId
WHERE
  races.year >= 2014 AND NOT results.fastestLapSpeed IS NULL AND {{LLMMap('Is this Formula 1 driver German?', driver_data.driver)}} = TRUE
ORDER BY
  speed DESC,
  driver_data.forename NULLS LAST,
  driver_data.surname NULLS LAST
LIMIT 1
