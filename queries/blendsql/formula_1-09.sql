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
  {{LLMMap('Was this Formula 1 driver born in 1980 or later?', driver_data.driver)}} = TRUE AND {{LLMMap('Is this Formula 1 driver British?', driver_data.driver)}} = TRUE AND {{LLMMap('Does this Formula 1 driver have an official three-letter driver code?', driver_data.driver)}} = TRUE
