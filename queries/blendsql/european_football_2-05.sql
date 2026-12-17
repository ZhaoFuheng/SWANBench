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
    "Match".season = '2009/2010' AND "Match".date >= '2010-01-01'
)
SELECT
  m.away_team
FROM m
WHERE
  {{LLMMap('Did the away team win this football match?', m.match_key)}} = TRUE AND {{LLMMap('Was this football match played in the Scotland Premier League?', m.match_key)}} = TRUE AND {{LLMMap('Did the away team score at least two goals in this football match?', m.match_key)}} = TRUE
GROUP BY
  m.away_team
ORDER BY
  COUNT(*) DESC,
  m.away_team NULLS LAST
LIMIT 1
