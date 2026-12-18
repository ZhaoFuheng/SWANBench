WITH driver_data AS (
  SELECT
    *,
    drivers.forename || ' ' || drivers.surname AS driver
  FROM drivers
)
SELECT DISTINCT
  driver_data.forename,
  driver_data.surname,
  {{LLMMap('What is the three-letter abbreviated code of this Formula 1 driver? Answer with the value only, without any other words.', driver_data.driver, return_type='str')}} AS code
FROM driver_data
WHERE
  driver_data.driverId IN (
    SELECT
      qualifying.driverId
    FROM qualifying
    INNER JOIN races
      ON races.raceId = qualifying.raceId
    WHERE
      races.year = 2016
  )
  AND (
    {{LLMMap('Is this Formula 1 driver Finnish?', driver_data.driver)}} = TRUE OR {{LLMMap('Is this Formula 1 driver Danish?', driver_data.driver)}} = TRUE
  )
