SELECT DISTINCT
  Player.player_name
FROM Player
WHERE
  Player.player_api_id IN (
    SELECT
      pa.player_api_id
    FROM Player_Attributes AS pa
    WHERE
      SUBSTRING(pa.date, 1, 4) = '2015' AND pa.heading_accuracy >= 80
  )
  AND {{LLMMap('Is this football player at least 185 cm tall?', Player.player_name)}} = TRUE
  AND {{LLMMap('Was this football player born in 1991 or later?', Player.player_name)}} = TRUE
  AND {{LLMMap('Does this football player prefer his left foot?', Player.player_name)}} = TRUE
