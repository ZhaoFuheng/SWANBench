"""SWAN 2.0 superhero-14: the Palimpzest program.

The steps of queries/aisql/superhero-14.sql in the order it writes them; each db.sem_* call is one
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
          "T1__height_cm" > 200
    """)
    f3 = db.sem_filter(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is this superhero published by Marvel Comics?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f5 = db.sem_filter(f4, on='T1__superhero_name', into='__swan_ai_2', name='superhero_name', question='Does this superhero have the superpower Super Strength?')
    f6 = db.sem_filter(f5, on='T1__superhero_name', into='__swan_ai_3', name='superhero_name', question='Does this superhero have the superpower Invulnerability?')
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
          CAST(COUNT(DISTINCT "T1__superhero_name") * 100.0 AS REAL) / (
            SELECT
              COUNT(DISTINCT S.superhero_name)
            FROM superhero AS S
            WHERE
              S.height_cm > 200
          )
        FROM __swan_frame
    """)
    return f8
