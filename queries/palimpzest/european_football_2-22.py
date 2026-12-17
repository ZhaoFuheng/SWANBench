"""SWAN 2.0 european_football_2-22: the Palimpzest program.

The steps of queries/aisql/european_football_2-22.sql in the order it writes them; each db.sem_* call is one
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
          "Player__weight" BETWEEN 195 AND 199
    """)
    f3 = db.sem_filter(f2, on='Player__player_name', into='__swan_ai_1', name='player_name', question='Is this football player at least 190 cm tall?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f5 = db.sem_filter(f4, on='Player__player_name', into='__swan_ai_2', name='player_name', question='Was this football player born after 1992?')
    f6 = db.sem_filter(f5, on='Player__player_name', into='__swan_ai_3', name='player_name', question='Was this football player born before 1980?')
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_2" OR "__swan_ai_3"
          )
    """)
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          COUNT(DISTINCT "Player__player_name" || '|' || CAST("Player__weight" AS TEXT))
        FROM __swan_frame
    """)
    return f8
