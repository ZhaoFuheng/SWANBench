SELECT DISTINCT
  {{LLMMap('What is the skin colour of this superhero?', T1.superhero_name, options=colour.colour, return_type='str')}}
FROM superhero AS T1
WHERE
  T1.superhero_name = 'Apocalypse'
