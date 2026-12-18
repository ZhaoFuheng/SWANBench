"""SWAN 2.0 superhero-24: the Palimpzest program.

The steps of queries/aisql/superhero-24.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          T1.id AS "T1__id",
          T1.power_name AS "T1__power_name"
        FROM superpower AS T1
    """)
    f2 = db.sem_filter(f1, on='T1__power_name', into='__swan_ai_1', name='power_name', question='Does the superhero Deathlok have this superpower?')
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
          "T1__power_name" AS power_name
        FROM __swan_frame
    """)
    return f4
