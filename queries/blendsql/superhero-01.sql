SELECT
  COUNT(DISTINCT T1.superhero_name || '|' || T2.attribute_id)
FROM hero_attribute AS T2
INNER JOIN superhero AS T1
  ON T1.id = T2.hero_id
WHERE
  T2.attribute_value = 100 AND {{LLMMap('Does this superhero have the superpower Super Strength?', T1.superhero_name)}} = TRUE
