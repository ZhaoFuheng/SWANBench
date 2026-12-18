WITH m AS (
  SELECT DISTINCT
    "Match".season,
    "Match".stage,
    SUBSTRING("Match".date, 1, 10) AS match_day,
    home.team_long_name AS home_team,
    away.team_long_name AS away_team,
    'Home team: ' || home.team_long_name || ', Away team: ' || away.team_long_name || ', Date: ' || SUBSTRING("Match".date, 1, 10) AS match_key
  FROM "Match"
  INNER JOIN Team AS home
    ON "Match".home_team_api_id = home.team_api_id
  INNER JOIN Team AS away
    ON "Match".away_team_api_id = away.team_api_id
  WHERE
    SUBSTRING("Match".date, 1, 10) = '2015-08-08'
)
SELECT
  m.home_team,
  m.away_team,
  {{LLMMap('In which country was this football match played?', m.match_key, options=('Belgium', 'England', 'France', 'Germany', 'Italy', 'Netherlands', 'Poland', 'Portugal', 'Scotland', 'Spain', 'Switzerland'), return_type='str')}} AS country
FROM m
