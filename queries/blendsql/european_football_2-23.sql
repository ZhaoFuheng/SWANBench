SELECT DISTINCT
  Player.player_name
FROM Player
WHERE
  Player.player_api_id IN (
    SELECT
      pa.player_api_id
    FROM Player_Attributes AS pa
    WHERE
      SUBSTRING(pa.date, 1, 4) = '2014' AND pa.overall_rating >= 80
  )
  AND {{LLMMap('Does this football player prefer his left foot?', Player.player_name)}} = TRUE
LIMIT 5
