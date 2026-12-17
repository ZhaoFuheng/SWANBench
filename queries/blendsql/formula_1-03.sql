WITH circuit_data AS (
  SELECT
    *,
    circuits.name || ', ' || circuits.location AS circuit
  FROM circuits
)
SELECT
  COUNT(DISTINCT races.name || '|' || CAST(races.year AS TEXT))
FROM circuit_data
INNER JOIN races
  ON races.circuitId = circuit_data.circuitId
WHERE
  {{LLMMap('Is this Formula 1 circuit in North or South America?', circuit_data.circuit)}} = TRUE AND races.year = 2010
