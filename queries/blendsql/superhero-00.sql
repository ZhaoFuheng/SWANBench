SELECT
  T1.power_name
FROM superpower AS T1
WHERE
  {{LLMMap('Does the superhero 3-D Man have this superpower?', T1.power_name)}} = TRUE
