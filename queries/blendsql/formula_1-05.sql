WITH circuit_data AS (
  SELECT
    *,
    circuits.name || ', ' || circuits.location AS circuit
  FROM circuits
)
SELECT DISTINCT
  circuit_data.name
FROM circuit_data
WHERE
  {{LLMMap('Is this Formula 1 circuit in the southern hemisphere?', circuit_data.circuit)}} = TRUE
LIMIT 3
