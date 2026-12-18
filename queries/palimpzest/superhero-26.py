"""SWAN 2.0 superhero-26: the Palimpzest program.

The steps of queries/aisql/superhero-26.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          T2.hero_id AS "T2__hero_id",
          T2.attribute_id AS "T2__attribute_id",
          T2.attribute_value AS "T2__attribute_value",
          T3.id AS "T3__id",
          T3.attribute_name AS "T3__attribute_name",
          T1.id AS "T1__id",
          T1.superhero_name AS "T1__superhero_name",
          T1.full_name AS "T1__full_name",
          T1.height_cm AS "T1__height_cm",
          T1.weight_kg AS "T1__weight_kg"
        FROM hero_attribute AS T2
        INNER JOIN attribute AS T3
          ON T2.attribute_id = T3.id
        INNER JOIN superhero AS T1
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
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T1__height_cm" > 180
    """)
    f4 = db.sem_filter(f3, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Is this superhero female?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT DISTINCT
          "T3__attribute_name" AS attribute_name
        FROM __swan_frame
    """)
    return f6
