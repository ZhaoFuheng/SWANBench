WITH fastest AS (
  SELECT DISTINCT
    races.name AS race_name,
    drivers.forename,
    drivers.surname,
    drivers.forename || ' ' || drivers.surname AS driver,
    CAST(results.fastestLapSpeed AS REAL) AS speed
  FROM results
  INNER JOIN races
    ON races.raceId = results.raceId
  INNER JOIN drivers
    ON drivers.driverId = results.driverId
  WHERE
    races.year = 2015 AND NOT results.fastestLapSpeed IS NULL
)
SELECT
  fastest.race_name,
  fastest.forename,
  fastest.surname,
  {{LLMMap('What is the nationality of this Formula 1 driver? Answer with the value only, without any other words.', fastest.driver, return_type='str')}} AS nationality
FROM fastest
ORDER BY
  fastest.speed DESC,
  fastest.race_name NULLS LAST,
  fastest.forename NULLS LAST,
  fastest.surname NULLS LAST
LIMIT 5
