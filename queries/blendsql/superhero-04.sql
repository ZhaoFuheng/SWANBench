SELECT
  T1.superhero_name
FROM superhero AS T1
INNER JOIN hero_attribute AS T2
  ON T1.id = T2.hero_id
WHERE
  T2.attribute_value = 100 AND {{LLMMap('Does this superhero have the superpower Telepathy?', T1.superhero_name)}} = TRUE
GROUP BY
  T1.superhero_name
HAVING
  COUNT(DISTINCT T2.attribute_id) >= 3
