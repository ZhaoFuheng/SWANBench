"""SWAN 2.0 superhero-20: the Palimpzest program.

The steps of queries/aisql/superhero-20.sql in the order it writes them; each db.sem_* call is one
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
          "superhero__height_cm" >= 250
    """)
    f3 = db.sem_filter(f2, on='superhero__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is this superhero of the Zombie race?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT DISTINCT
          "superhero__superhero_name" AS superhero_name,
          CASE
            WHEN "superhero__weight_kg" >= 200
            THEN (
              CASE WHEN "__swan_ai_1" THEN 1 ELSE 0 END
            )
          END AS zombie
        FROM __swan_frame
    """)
    return f4
