WITH r AS (
  SELECT DISTINCT
    Player.player_name,
    Player.weight,
    pa.date AS record_date,
    pa.overall_rating
  FROM Player
  INNER JOIN Player_Attributes AS pa
    ON Player.player_api_id = pa.player_api_id
  WHERE
    SUBSTRING(pa.date, 1, 4) = '2010'
)
SELECT
  r.player_name,
  r.overall_rating,
  {{LLMMap('When was this football player born? Answer with the date only, in YYYY-MM-DD format.', r.player_name, return_type='str')}} AS birthday
FROM r
ORDER BY
  r.overall_rating DESC,
  r.player_name NULLS LAST,
  r.weight NULLS LAST,
  r.record_date NULLS LAST
LIMIT 5
