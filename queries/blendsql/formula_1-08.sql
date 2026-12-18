SELECT
  CASE WHEN NOT results.time IS NULL THEN {{LLMMap('What is the nationality of this Formula 1 constructor? Answer with the value only, without any other words.', constructors.name, return_type='str')}} END AS constructor_nationality,
  COUNT(
    DISTINCT drivers.forename || '|' || drivers.surname || '|' || CAST(results.raceId AS TEXT)
  ) AS results
FROM results
INNER JOIN races
  ON races.raceId = results.raceId
INNER JOIN constructors
  ON constructors.constructorId = results.constructorId
INNER JOIN drivers
  ON drivers.driverId = results.driverId
WHERE
  races.year = 2008
GROUP BY
  constructor_nationality
