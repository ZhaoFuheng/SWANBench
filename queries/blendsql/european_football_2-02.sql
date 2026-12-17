WITH p AS (
  SELECT DISTINCT
    Player.player_name,
    Player.weight
  FROM Player
  WHERE
    Player.weight >= 200
), grp AS (
  SELECT
    p.player_name,
    CAST({{LLMMap('What is the height of this football player in centimetres? Answer with the number only.', p.player_name, return_type='str')}} AS REAL) AS height
  FROM p
  WHERE
    {{LLMMap('Was this football player born between 1990 and 1995?', p.player_name)}} = TRUE
)
SELECT
  COUNT(*)
FROM grp
WHERE
  grp.height > (
    SELECT
      AVG(g2.height)
    FROM grp AS g2
  )
