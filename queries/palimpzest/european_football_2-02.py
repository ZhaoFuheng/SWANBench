"""SWAN 2.0 european_football_2-02: the Palimpzest program.

The steps of queries/aisql/european_football_2-02.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          Player.player_name,
          Player.weight
        FROM Player
        WHERE
          Player.weight >= 200
    """)
    db.table('p', f1)
    f2 = db.sql("""
        SELECT
          p.player_name AS "p__player_name",
          p.weight AS "p__weight"
        FROM p
    """)
    f3 = db.sem_filter(f2, on='p__player_name', into='__swan_ai_1', name='player_name', question='Was this football player born between 1990 and 1995?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f5 = db.sem_map(f4, on='p__player_name', into='__swan_ai_2', name='player_name', question='What is the height of this football player in centimetres?', suffix=' Answer with the number only.')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          "p__player_name" AS player_name,
          CAST("__swan_ai_2" AS REAL) AS height
        FROM __swan_frame
    """)
    db.table('grp', f6)
    f7 = db.sql("""
        SELECT
          COUNT(*)
        FROM grp
        WHERE
          grp.height > (
            SELECT
              AVG(g2.height)
            FROM grp AS g2
          )
    """)
    return f7
