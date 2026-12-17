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
    "Match".season = '2012/2013' AND "Match".stage <= 3
), g AS (
  SELECT
    {{LLMMap('Which league was this football match played in?', m.match_key, options=('Belgium Jupiler League', 'England Premier League', 'France Ligue 1', 'Germany 1. Bundesliga', 'Italy Serie A', 'Netherlands Eredivisie', 'Poland Ekstraklasa', 'Portugal Liga ZON Sagres', 'Scotland Premier League', 'Spain LIGA BBVA', 'Switzerland Super League'), return_type='str')}} AS league,
    CAST({{LLMMap('How many goals were scored in total in this football match? Answer with the number only.', m.match_key, return_type='str')}} AS REAL) AS goals
  FROM m
)
SELECT
  g.league
FROM g
GROUP BY
  g.league
HAVING
  SUM(g.goals) > (
    SELECT
      CAST(SUM(g2.goals) AS REAL) / COUNT(DISTINCT g2.league)
    FROM g AS g2
  )
