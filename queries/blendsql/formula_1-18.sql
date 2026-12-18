SELECT
  constructors.name,
  constructorStandings.points,
  {{LLMMap('What is the English Wikipedia URL of this Formula 1 constructor? Answer with the value only, without any other words.', constructors.name, return_type='str')}} AS url
FROM constructorStandings
INNER JOIN races
  ON races.raceId = constructorStandings.raceId
INNER JOIN constructors
  ON constructors.constructorId = constructorStandings.constructorId
WHERE
  races.year = 2009
ORDER BY
  constructorStandings.points DESC,
  constructors.name NULLS LAST,
  races.name NULLS LAST
LIMIT 5
