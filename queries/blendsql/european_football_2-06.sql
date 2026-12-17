SELECT DISTINCT
  Player.player_name
FROM Player
WHERE
  Player.player_api_id IN (
    SELECT
      pa.player_api_id
    FROM Player_Attributes AS pa
    WHERE
      SUBSTRING(pa.date, 1, 4) BETWEEN '2013' AND '2015' AND pa.sprint_speed >= 93
  )
  AND {{LLMMap('Was this football player born before 1990?', Player.player_name)}} = TRUE
LIMIT 5
