"""SWAN 2.0 european_football_2-20: the Palimpzest program.

The steps of queries/aisql/european_football_2-20.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          Player.id AS "Player__id",
          Player.player_api_id AS "Player__player_api_id",
          Player.player_name AS "Player__player_name",
          Player.player_fifa_api_id AS "Player__player_fifa_api_id",
          Player.weight AS "Player__weight"
        FROM Player
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "Player__player_api_id" IN (
            SELECT
              pa.player_api_id
            FROM Player_Attributes AS pa
            WHERE
              SUBSTRING(pa.date, 1, 4) = '2014' AND pa.finishing >= 80
          )
    """)
    f3 = db.sem_filter(f2, on='Player__player_name', into='__swan_ai_1', name='player_name', question='Is this football player shorter than 180 cm?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f5 = db.sem_filter(f4, on='Player__player_name', into='__swan_ai_2', name='player_name', question='Does this football player prefer his right foot?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    f7 = db.sem_filter(f6, on='Player__player_name', into='__swan_ai_3', name='player_name', question='Was this football player born before 1988?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT DISTINCT
          "Player__player_name" AS player_name
        FROM __swan_frame
    """)
    return f9
