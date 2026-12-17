"""SWAN 2.0 superhero-04: the Palimpzest program.

The steps of queries/aisql/superhero-04.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          T1.id AS "T1__id",
          T1.superhero_name AS "T1__superhero_name",
          T1.full_name AS "T1__full_name",
          T1.height_cm AS "T1__height_cm",
          T1.weight_kg AS "T1__weight_kg",
          T2.hero_id AS "T2__hero_id",
          T2.attribute_id AS "T2__attribute_id",
          T2.attribute_value AS "T2__attribute_value"
        FROM superhero AS T1
        INNER JOIN hero_attribute AS T2
          ON T1.id = T2.hero_id
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T2__attribute_value" = 100
    """)
    f3 = db.sem_filter(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Does this superhero have the superpower Telepathy?')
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
        GROUP BY
          "T1__superhero_name"
        HAVING
          COUNT(DISTINCT "T2__attribute_id") >= 3
    """)
    return f5
