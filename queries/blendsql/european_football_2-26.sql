SELECT DISTINCT
  Player.player_name
FROM Player
WHERE
  Player.weight < 130 AND {{LLMMap('Is this football player shorter than 170 cm?', Player.player_name)}} = TRUE
