"""SWAN 2.0 superhero-25: the Palimpzest program.

The steps of queries/aisql/superhero-25.sql in the order it writes them; each db.sem_* call is one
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
    f2 = db.sem_filter(f1, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is this superhero female?')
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
          *
        FROM __swan_frame
        WHERE
          "T1__height_cm" > 190
    """)
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T1__weight_kg" > 0
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT DISTINCT
          "T1__superhero_name" AS superhero_name,
          "T1__weight_kg" AS weight_kg
        FROM __swan_frame
    """)
    db.table('tall_female', f6)
    f7 = db.sql("""
        SELECT
          AVG(tall_female.weight_kg)
        FROM tall_female
    """)
    return f7
