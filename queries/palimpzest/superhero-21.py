"""SWAN 2.0 superhero-21: the Palimpzest program.

The steps of queries/aisql/superhero-21.sql in the order it writes them; each db.sem_* call is one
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
          "T1__weight_kg" > 100
    """)
    f3 = db.sem_filter(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is the alignment of this superhero Bad?')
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
        SELECT
          "T1__superhero_name" AS superhero_name
        FROM __swan_frame
    """)
    db.table('bad', f5)
    f6 = db.sql("""
        SELECT
          B.superhero_name AS "B__superhero_name"
        FROM bad AS B
    """)
    f7 = db.sem_filter(f6, on='B__superhero_name', into='__swan_ai_2', name='superhero_name', question='Is this superhero published by Marvel Comics?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT
          "B__superhero_name" AS superhero_name
        FROM __swan_frame
    """)
    db.table('bad_marvel', f9)
    f10 = db.sql("""
        SELECT
          CAST((
            SELECT
              COUNT(DISTINCT bad.superhero_name)
            FROM bad
          ) * 100.0 AS REAL) / (
            SELECT
              COUNT(DISTINCT S.superhero_name)
            FROM superhero AS S
            WHERE
              S.weight_kg > 100
          ) AS percentage,
          (
            SELECT
              COUNT(DISTINCT bad_marvel.superhero_name)
            FROM bad_marvel
          ) AS marvel
    """)
    return f10
