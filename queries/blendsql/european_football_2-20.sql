SELECT DISTINCT
  Player.player_name
FROM Player
WHERE
  Player.player_api_id IN (
    SELECT
      pa.player_api_id
    FROM Player_Attributes AS pa
    WHERE
      SUBSTRING(pa.date, 1, 4) = '2014' AND pa.finishing >= 80
  )
  AND {{LLMMap('Is this football player shorter than 180 cm?', Player.player_name)}} = TRUE
  AND {{LLMMap('Does this football player prefer his right foot?', Player.player_name)}} = TRUE
  AND {{LLMMap('Was this football player born before 1988?', Player.player_name)}} = TRUE
