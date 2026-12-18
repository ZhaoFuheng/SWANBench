WITH driver_data AS (
  SELECT
    *,
    drivers.forename || ' ' || drivers.surname AS driver
  FROM drivers
)
SELECT DISTINCT
  driver_data.forename,
  driver_data.surname,
  results.position,
  CASE WHEN NOT results.time IS NULL THEN {{LLMMap('What is the date of birth of this Formula 1 driver? Answer with the date only, in YYYY-MM-DD format.', driver_data.driver, return_type='str')}} END AS dob
FROM driver_data
INNER JOIN results
  ON results.driverId = driver_data.driverId
WHERE
  results.raceId = 872 AND results.position <= 10
