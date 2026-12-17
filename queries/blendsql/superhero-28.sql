SELECT DISTINCT
  T1.superhero_name
FROM superhero AS T1
WHERE
  {{LLMMap('Does this superhero have brown eyes?', T1.superhero_name)}} = TRUE AND T1.height_cm BETWEEN 170 AND 175
