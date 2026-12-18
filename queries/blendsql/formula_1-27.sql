WITH driver_data AS (
  SELECT
    *,
    drivers.forename || ' ' || drivers.surname AS driver
  FROM drivers
)
SELECT DISTINCT
  driver_data.forename,
  driver_data.surname
FROM driver_data
WHERE
  {{LLMMap('Is this Formula 1 driver Japanese?', driver_data.driver)}} = TRUE
LIMIT 5
