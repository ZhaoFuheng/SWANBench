"""SWAN 2.0 european_football_2-09: the Palimpzest program.

The steps of queries/aisql/european_football_2-09.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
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
    """)
    db.table('m', f1)
    f2 = db.sql("""
        SELECT
          m.season AS "m__season",
          m.stage AS "m__stage",
          m.match_day AS "m__match_day",
          m.home_team AS "m__home_team",
          m.away_team AS "m__away_team",
          m.match_key AS "m__match_key"
        FROM m
    """)
    f3 = db.sem_classify(f2, on='m__match_key', into='__swan_ai_1', name='match_key', question='Which league was this football match played in?', labels=['Belgium Jupiler League', 'England Premier League', 'France Ligue 1', 'Germany 1. Bundesliga', 'Italy Serie A', 'Netherlands Eredivisie', 'Poland Ekstraklasa', 'Portugal Liga ZON Sagres', 'Scotland Premier League', 'Spain LIGA BBVA', 'Switzerland Super League'])
    f4 = db.sem_map(f3, on='m__match_key', into='__swan_ai_2', name='match_key', question='How many goals were scored in total in this football match?', suffix=' Answer with the number only.')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          "__swan_ai_1" AS league,
          CAST("__swan_ai_2" AS REAL) AS goals
        FROM __swan_frame
    """)
    db.table('g', f5)
    f6 = db.sql("""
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
    """)
    return f6
