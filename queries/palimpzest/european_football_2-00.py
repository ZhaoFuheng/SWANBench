"""SWAN 2.0 european_football_2-00: the Palimpzest program.

The steps of queries/aisql/european_football_2-00.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          Player.player_name,
          Player.weight
        FROM Player
        WHERE
          Player.weight > 200
    """)
    db.table('p', f1)
    f2 = db.sql("""
        SELECT
          p.player_name AS "p__player_name",
          p.weight AS "p__weight"
        FROM p
    """)
    f3 = db.sem_map(f2, on='p__player_name', into='__swan_ai_1', name='player_name', question='What is the height of this football player in centimetres, rounded to a whole number?', suffix=' Answer with the number only.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "p__player_name" AS player_name,
          "p__weight" AS weight,
          CAST("__swan_ai_1" AS REAL) AS height
        FROM __swan_frame
        ORDER BY
          "p__weight" DESC,
          "p__player_name" NULLS LAST
        LIMIT 10
    """)
    return f4
