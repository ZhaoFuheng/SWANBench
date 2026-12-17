"""SWAN 2.0 superhero-22: the Palimpzest program.

The steps of queries/aisql/superhero-22.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          superhero.id AS "superhero__id",
          superhero.superhero_name AS "superhero__superhero_name",
          superhero.full_name AS "superhero__full_name",
          superhero.height_cm AS "superhero__height_cm",
          superhero.weight_kg AS "superhero__weight_kg"
        FROM superhero
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "superhero__weight_kg" > 100
    """)
    f3 = db.sem_filter(f2, on='superhero__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is this superhero published by DC Comics?')
    f4 = db.sem_filter(f3, on='superhero__superhero_name', into='__swan_ai_2', name='superhero_name', question='Is this superhero published by Marvel Comics?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_1" OR "__swan_ai_2"
          )
    """)
    f6 = db.sem_filter(f5, on='superhero__superhero_name', into='__swan_ai_3', name='superhero_name', question='Does this superhero have the superpower Flight?')
    f7 = db.sem_filter(f6, on='superhero__superhero_name', into='__swan_ai_4', name='superhero_name', question='Does this superhero have the superpower Super Strength?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_3" OR "__swan_ai_4"
          )
    """)
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT
          COUNT(DISTINCT "superhero__superhero_name")
        FROM __swan_frame
    """)
    return f9
