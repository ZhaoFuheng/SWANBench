WITH circuit_data AS (
  SELECT
    *,
    circuits.name || ', ' || circuits.location AS circuit
  FROM circuits
)
SELECT DISTINCT
  races.year,
  {{LLMMap('Which country is this Formula 1 circuit in? Answer with the value only, without any other words.', circuit_data.circuit, return_type='str')}} AS country
FROM circuit_data
INNER JOIN races
  ON races.circuitId = circuit_data.circuitId
WHERE
  circuit_data.location = 'Shanghai'
