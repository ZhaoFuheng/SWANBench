SELECT
  COUNT(DISTINCT Player.player_name || '|' || CAST(Player.weight AS TEXT))
FROM Player
INNER JOIN Player_Attributes AS pa
  ON Player.player_api_id = pa.player_api_id
WHERE
  Player.weight < 140 AND (
    {{LLMMap('Does this football player prefer his left foot?', Player.player_name)}} = TRUE OR {{LLMMap('Is this football player shorter than 170 cm?', Player.player_name)}} = TRUE
  )
