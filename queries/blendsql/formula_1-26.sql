WITH driver_data AS (
  SELECT
    *,
    drivers.forename || ' ' || drivers.surname AS driver
  FROM drivers
)
SELECT DISTINCT
  driver_data.forename,
  driver_data.surname,
  {{LLMMap('What is the nationality of this Formula 1 driver? Answer with the value only, without any other words.', driver_data.driver, return_type='str')}} AS nationality
FROM driverStandings
INNER JOIN races
  ON races.raceId = driverStandings.raceId
INNER JOIN driver_data
  ON driver_data.driverId = driverStandings.driverId
WHERE
  races.year >= 2000 AND driverStandings.position = 1
