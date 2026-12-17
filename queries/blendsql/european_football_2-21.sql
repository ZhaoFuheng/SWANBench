SELECT DISTINCT
  Player.player_name
FROM Player
WHERE
  Player.weight = 187 AND {{LLMMap('Is this football player at least 193 cm tall?', Player.player_name)}} = TRUE
LIMIT 10
