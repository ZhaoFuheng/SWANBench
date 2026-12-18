SELECT DISTINCT
  {{LLMMap('What is the race of this superhero?', T1.superhero_name, options=race.race, return_type='str')}}
FROM superhero AS T1
WHERE
  T1.superhero_name = 'Copycat'
