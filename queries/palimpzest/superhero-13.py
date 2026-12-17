"""SWAN 2.0 superhero-13: the Palimpzest program.

The steps of queries/aisql/superhero-13.sql in the order it writes them; each db.sem_* call is one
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
          T2.attribute_value AS "T2__attribute_value",
          T3.id AS "T3__id",
          T3.attribute_name AS "T3__attribute_name"
        FROM superhero AS T1
        INNER JOIN hero_attribute AS T2
          ON T1.id = T2.hero_id
        INNER JOIN attribute AS T3
          ON T2.attribute_id = T3.id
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
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "T1__superhero_name" AS superhero_name,
          "T3__attribute_name" AS attribute_name,
          "T2__attribute_value" AS attribute_value
        FROM __swan_frame
    """)
    db.table('marvel', f5)
    f6 = db.sql("""
        SELECT
          marvel.attribute_name,
          AVG(marvel.attribute_value)
        FROM marvel
        GROUP BY
          marvel.attribute_name
    """)
    return f6
