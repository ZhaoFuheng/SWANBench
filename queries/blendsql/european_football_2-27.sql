SELECT DISTINCT
  Team.team_long_name
FROM Team
WHERE
  {{LLMMap('Does the three-letter short name of this football team start with the letter B?', Team.team_long_name)}} = TRUE
  AND Team.team_api_id IN (
    SELECT
      ta.team_api_id
    FROM Team_Attributes AS ta
    WHERE
      SUBSTRING(ta.date, 1, 4) = '2012' AND ta.buildUpPlayPassing > 60
  )
