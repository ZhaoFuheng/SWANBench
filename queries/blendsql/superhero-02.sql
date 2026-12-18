SELECT
  COUNT(DISTINCT T1.superhero_name)
FROM superhero AS T1
WHERE
  {{LLMMap('Does this superhero have the superpower Super Strength?', T1.superhero_name)}} = TRUE AND T1.height_cm > 200
