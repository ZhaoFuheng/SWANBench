SELECT DISTINCT
  T1.superhero_name
FROM superhero AS T1
WHERE
  {{LLMMap('Is this superhero of the Alien race?', T1.superhero_name)}} = TRUE
LIMIT 5
