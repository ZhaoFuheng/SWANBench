SELECT DISTINCT
  superhero.superhero_name,
  CASE
    WHEN superhero.weight_kg >= 200
    THEN (
      CASE WHEN {{LLMMap('Is this superhero of the Zombie race?', superhero.superhero_name)}} = TRUE THEN 1 ELSE 0 END
    )
  END AS zombie
FROM superhero
WHERE
  superhero.height_cm >= 250
