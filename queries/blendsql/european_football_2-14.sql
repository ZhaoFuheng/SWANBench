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
    SUBSTRING(pa.date, 1, 4) = '2016'
)
SELECT
  r.player_name,
  r.overall_rating,
  {{LLMMap('Which foot does this football player prefer?', r.player_name, options=('left', 'right'), return_type='str')}} AS preferred_foot
FROM r
ORDER BY
  r.overall_rating DESC,
  r.player_name NULLS LAST,
  r.weight NULLS LAST,
  r.record_date NULLS LAST
LIMIT 10
