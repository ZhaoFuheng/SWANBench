WITH p AS (
  SELECT DISTINCT
    Player.player_name,
    Player.weight
  FROM Player
  WHERE
    Player.weight > 200
)
SELECT
  p.player_name,
  p.weight,
  CAST({{LLMMap('What is the height of this football player in centimetres, rounded to a whole number? Answer with the number only.', p.player_name, return_type='str')}} AS REAL) AS height
FROM p
ORDER BY
  p.weight DESC,
  p.player_name NULLS LAST
LIMIT 10
