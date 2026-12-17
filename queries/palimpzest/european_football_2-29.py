"""SWAN 2.0 european_football_2-29: the Palimpzest program.

The steps of queries/aisql/european_football_2-29.sql in the order it writes them; each db.sem_* call is one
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
          SUBSTRING("Match".date, 1, 10) = '2015-08-08'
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
    f3 = db.sem_classify(f2, on='m__match_key', into='__swan_ai_1', name='match_key', question='In which country was this football match played?', labels=['Belgium', 'England', 'France', 'Germany', 'Italy', 'Netherlands', 'Poland', 'Portugal', 'Scotland', 'Spain', 'Switzerland'])
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "m__home_team" AS home_team,
          "m__away_team" AS away_team,
          "__swan_ai_1" AS country
        FROM __swan_frame
    """)
    return f4
