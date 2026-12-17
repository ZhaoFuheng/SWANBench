"""SWAN 2.0 european_football_2-11: the Palimpzest program.

The steps of queries/aisql/european_football_2-11.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          Team.id AS "Team__id",
          Team.team_api_id AS "Team__team_api_id",
          Team.team_fifa_api_id AS "Team__team_fifa_api_id",
          Team.team_long_name AS "Team__team_long_name"
        FROM Team
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "Team__team_long_name" = 'Queens Park Rangers'
    """)
    f3 = db.sem_map(f2, on='Team__team_long_name', into='__swan_ai_1', name='team_long_name', question='What is the three-letter short name of this football team?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT DISTINCT
          "__swan_ai_1" AS team_short_name
        FROM __swan_frame
    """)
    return f4
