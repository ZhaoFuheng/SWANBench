"""SWAN 2.0 superhero-15: the Palimpzest program.

The steps of queries/aisql/superhero-15.sql in the order it writes them; each db.sem_* call is one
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
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T1__height_cm" BETWEEN 160 AND 180
    """)
    f3 = db.sem_filter(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is this superhero published by DC Comics?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f5 = db.sem_filter(f4, on='T1__superhero_name', into='__swan_ai_2', name='superhero_name', question='Is this superhero female?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    f7 = db.sem_filter(f6, on='T1__superhero_name', into='__swan_ai_3', name='superhero_name', question='Is this superhero of the Human race?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    f9 = db.sem_filter(f8, on='T1__superhero_name', into='__swan_ai_4', name='superhero_name', question='Does this superhero have the superpower Flight?')
    db.table('__swan_frame', f9)
    f10 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_4"
    """)
    db.table('__swan_frame', f10)
    f11 = db.sql("""
        SELECT
          COUNT(DISTINCT "T1__superhero_name")
        FROM __swan_frame
    """)
    return f11
