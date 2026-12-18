SELECT
  COUNT(DISTINCT superhero.superhero_name)
FROM superhero
WHERE
  superhero.weight_kg > 100
  AND (
    {{LLMMap('Is this superhero published by DC Comics?', superhero.superhero_name)}} = TRUE OR {{LLMMap('Is this superhero published by Marvel Comics?', superhero.superhero_name)}} = TRUE
  )
  AND (
    {{LLMMap('Does this superhero have the superpower Flight?', superhero.superhero_name)}} = TRUE OR {{LLMMap('Does this superhero have the superpower Super Strength?', superhero.superhero_name)}} = TRUE
  )
