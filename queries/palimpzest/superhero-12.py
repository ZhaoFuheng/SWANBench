"""SWAN 2.0 superhero-12: the Palimpzest program.

The steps of queries/aisql/superhero-12.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          T1.id AS "T1__id",
          T1.superhero_name AS "T1__superhero_name",
          T1.full_name AS "T1__full_name",
          T1.height_cm AS "T1__height_cm",
          T1.weight_kg AS "T1__weight_kg"
        FROM superhero AS T1
    """)
    f2 = db.sem_filter(f1, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is the alignment of this superhero Good?')
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f4 = db.sem_filter(f3, on='T1__superhero_name', into='__swan_ai_2', name='superhero_name', question='Is this superhero published by Marvel Comics?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    f6 = db.sem_filter(f5, on='T1__superhero_name', into='__swan_ai_3', name='superhero_name', question='Does this superhero have blue eyes?')
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    f8 = db.sem_filter(f7, on='T1__superhero_name', into='__swan_ai_4', name='superhero_name', question='Does this superhero have the superpower Flight?')
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_4"
    """)
    db.table('__swan_frame', f9)
    f10 = db.sql("""
        SELECT
          COUNT(DISTINCT "T1__superhero_name")
        FROM __swan_frame
    """)
    return f10
