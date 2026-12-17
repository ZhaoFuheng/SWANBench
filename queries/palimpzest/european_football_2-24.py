"""SWAN 2.0 european_football_2-24: the Palimpzest program.

The steps of queries/aisql/european_football_2-24.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          Team.team_long_name,
          ta.buildUpPlaySpeedClass
        FROM Team
        INNER JOIN Team_Attributes AS ta
          ON Team.team_api_id = ta.team_api_id
        WHERE
          SUBSTRING(ta.date, 1, 4) = '2015'
          AND ta.buildUpPlayPassingClass IN ('Long', 'Short')
    """)
    db.table('t', f1)
    f2 = db.sql("""
        SELECT
          t.team_long_name AS "t__team_long_name",
          t.buildUpPlaySpeedClass AS "t__buildUpPlaySpeedClass"
        FROM t
    """)
    f3 = db.sem_map(f2, on='t__team_long_name', into='__swan_ai_1', name='team_long_name', question='What is the three-letter short name of this football team?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "t__team_long_name" AS team_long_name,
          CASE WHEN "t__buildUpPlaySpeedClass" = 'Balanced' THEN "__swan_ai_1" END AS team_short_name
        FROM __swan_frame
    """)
    return f4
