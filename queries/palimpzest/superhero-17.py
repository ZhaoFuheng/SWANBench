"""SWAN 2.0 superhero-17: the Palimpzest program.

The steps of queries/aisql/superhero-17.sql in the order it writes them; each db.sem_* call is one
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
          "T1__superhero_name" = 'Copycat'
    """)
    f3 = db.sem_classify(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='What is the race of this superhero?', labels=db.labels('race', 'race'))
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT DISTINCT
          "__swan_ai_1"
        FROM __swan_frame
    """)
    return f4
