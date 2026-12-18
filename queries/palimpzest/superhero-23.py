"""SWAN 2.0 superhero-23: the Palimpzest program.

The steps of queries/aisql/superhero-23.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          S.superhero_name AS superhero_name,
          S.weight_kg AS weight_kg
        FROM superhero AS S
        WHERE
          S.height_cm > 200 AND NOT S.weight_kg IS NULL
    """)
    db.table('__swan_sub_1', f1)
    f2 = db.sql("""
        SELECT
          T1.superhero_name AS "T1__superhero_name",
          T1.weight_kg AS "T1__weight_kg"
        FROM __swan_sub_1 AS T1
    """)
    f3 = db.sem_classify(f2, on='T1__superhero_name', into='__swan_ai_2', name='superhero_name', question='What is the eye colour of this superhero?', labels=db.labels('colour', 'colour'))
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "T1__superhero_name" AS superhero_name,
          "__swan_ai_2" AS eye_colour
        FROM __swan_frame
        ORDER BY
          "T1__weight_kg" DESC,
          "T1__superhero_name" NULLS LAST
        LIMIT 5
    """)
    return f4
