SELECT
  COUNT(DISTINCT T1.superhero_name)
FROM superhero AS T1
WHERE
  T1.weight_kg > 80 AND {{LLMMap('Is this superhero male?', T1.superhero_name)}} = TRUE AND {{LLMMap('Is this superhero published by Marvel Comics?', T1.superhero_name)}} = TRUE AND {{LLMMap('Does this superhero have yellow eyes?', T1.superhero_name)}} = TRUE AND {{LLMMap('Does this superhero have the superpower Super Strength?', T1.superhero_name)}} = TRUE
