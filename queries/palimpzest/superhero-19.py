"""SWAN 2.0 superhero-19: the Palimpzest program.

The steps of queries/aisql/superhero-19.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          S.superhero_name AS superhero_name,
          T2.total AS total
        FROM superhero AS S
        INNER JOIN (
          SELECT
            T.hero_id AS hero_id,
            SUM(T.attribute_value) AS total
          FROM hero_attribute AS T
          GROUP BY
            T.hero_id
        ) AS T2
          ON S.id = T2.hero_id
    """)
    db.table('__swan_sub_1', f1)
    f2 = db.sql("""
        SELECT
          T1.superhero_name AS "T1__superhero_name",
          T1.total AS "T1__total"
        FROM __swan_sub_1 AS T1
    """)
    f3 = db.sem_classify(f2, on='T1__superhero_name', into='__swan_ai_2', name='superhero_name', question='Does this superhero have the superpower Super Strength?', labels=['Yes', 'No'])
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "T1__superhero_name" AS superhero_name,
          "__swan_ai_2" AS super_strength
        FROM __swan_frame
        ORDER BY
          "T1__total" DESC,
          "T1__superhero_name" NULLS LAST
        LIMIT 5
    """)
    return f4
