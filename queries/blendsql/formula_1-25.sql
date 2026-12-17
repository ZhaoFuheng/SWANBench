WITH race_data AS (
  SELECT
    *,
    CAST(races.year AS TEXT) || ' ' || races.name AS race
  FROM races
), circuit_data AS (
  SELECT
    *,
    circuits.name || ', ' || circuits.location AS circuit
  FROM circuits
)
SELECT DISTINCT
  race_data.year,
  race_data.name
FROM race_data
INNER JOIN circuit_data
  ON circuit_data.circuitId = race_data.circuitId
WHERE
  race_data.year BETWEEN 1980 AND 1999
  AND {{LLMMap('Was this Formula 1 race held in July?', race_data.race)}} = TRUE
  AND {{LLMMap('Is this Formula 1 circuit north of 51.5 degrees latitude?', circuit_data.circuit)}} = TRUE
  AND {{LLMMap('Is this Formula 1 circuit in the UK?', circuit_data.circuit)}} = TRUE
