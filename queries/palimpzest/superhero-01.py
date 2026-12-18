"""SWAN 2.0 superhero-01: the Palimpzest program.

The steps of queries/aisql/superhero-01.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          T2.hero_id AS "T2__hero_id",
          T2.attribute_id AS "T2__attribute_id",
          T2.attribute_value AS "T2__attribute_value",
          T1.id AS "T1__id",
          T1.superhero_name AS "T1__superhero_name",
          T1.full_name AS "T1__full_name",
          T1.height_cm AS "T1__height_cm",
          T1.weight_kg AS "T1__weight_kg"
        FROM hero_attribute AS T2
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
    f3 = db.sem_filter(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Does this superhero have the superpower Super Strength?')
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
          COUNT(DISTINCT "T1__superhero_name" || '|' || "T2__attribute_id")
        FROM __swan_frame
    """)
    return f5
