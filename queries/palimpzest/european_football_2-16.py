"""SWAN 2.0 european_football_2-16: the Palimpzest program.

The steps of queries/aisql/european_football_2-16.sql in the order it writes them; each db.sem_* call is one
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
    f2 = db.sem_filter(f1, on='Team__team_long_name', into='__swan_ai_1', name='team_long_name', question='Does the three-letter short name of this football team start with the letter L?')
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "Team__team_api_id" IN (
            SELECT
              ta.team_api_id
            FROM Team_Attributes AS ta
            WHERE
              SUBSTRING(ta.date, 1, 4) = '2015' AND ta.chanceCreationPassingClass = 'Risky'
          )
    """)
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "Team__team_long_name" AS team_long_name
        FROM __swan_frame
    """)
    return f5
