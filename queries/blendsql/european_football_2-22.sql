SELECT
  COUNT(DISTINCT Player.player_name || '|' || CAST(Player.weight AS TEXT))
FROM Player
WHERE
  Player.weight BETWEEN 195 AND 199
  AND {{LLMMap('Is this football player at least 190 cm tall?', Player.player_name)}} = TRUE
  AND (
    {{LLMMap('Was this football player born after 1992?', Player.player_name)}} = TRUE OR {{LLMMap('Was this football player born before 1980?', Player.player_name)}} = TRUE
  )
