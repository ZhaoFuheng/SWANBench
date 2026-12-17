SELECT
  T1.superhero_name,
  {{LLMMap('What is the eye colour of this superhero?', T1.superhero_name, options=colour.colour, return_type='str')}} AS eye_colour
FROM (
  SELECT DISTINCT
    S.superhero_name AS superhero_name,
    S.weight_kg AS weight_kg
  FROM superhero AS S
  WHERE
    S.height_cm > 200 AND NOT S.weight_kg IS NULL
) AS T1
ORDER BY
  T1.weight_kg DESC,
  T1.superhero_name NULLS LAST
LIMIT 5
