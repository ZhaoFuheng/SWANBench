"""SWAN 2.0 european_football_2-21: the Palimpzest program.

The steps of queries/aisql/european_football_2-21.sql in the order it writes them; each db.sem_* call is one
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
          "Player__weight" = 187
    """)
    f3 = db.sem_filter(f2, on='Player__player_name', into='__swan_ai_1', name='player_name', question='Is this football player at least 193 cm tall?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "Player__player_name" AS player_name
        FROM __swan_frame
        LIMIT 10
    """)
    return f5
