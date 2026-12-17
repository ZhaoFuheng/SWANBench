SELECT DISTINCT
  ta.buildUpPlayPassingClass
FROM Team
INNER JOIN Team_Attributes AS ta
  ON Team.team_api_id = ta.team_api_id
WHERE
  {{LLMMap('Is CLB the three-letter short name of this football team?', Team.team_long_name)}} = TRUE AND SUBSTRING(ta.date, 1, 4) = '2015'
