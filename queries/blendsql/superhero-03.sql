SELECT DISTINCT
  T1.superhero_name
FROM superhero AS T1
WHERE
  T1.height_cm > 180 AND {{LLMMap('Does this superhero have blue eyes?', T1.superhero_name)}} = TRUE
LIMIT 10
