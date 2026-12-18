SELECT DISTINCT
  {{LLMMap('What is the three-letter short name of this football team? Answer with the value only, without any other words.', Team.team_long_name, return_type='str')}} AS team_short_name
FROM Team
WHERE
  Team.team_long_name = 'Queens Park Rangers'
