"""SWAN 2.0 superhero-10: the Palimpzest program.

The steps of queries/aisql/superhero-10.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          S.superhero_name AS superhero_name,
          S.full_name AS full_name,
          S.height_cm AS height_cm
        FROM superhero AS S
        WHERE
          S.weight_kg BETWEEN 100 AND 200 AND NOT S.height_cm IS NULL
    """)
    db.table('__swan_sub_1', f1)
    f2 = db.sql("""
        SELECT
          T1.superhero_name AS "T1__superhero_name",
          T1.full_name AS "T1__full_name",
          T1.height_cm AS "T1__height_cm"
        FROM __swan_sub_1 AS T1
    """)
    f3 = db.sem_classify(f2, on='T1__superhero_name', into='__swan_ai_2', name='superhero_name', question='Which publisher publishes this superhero?', labels=['ABC Studios', 'DC Comics', 'Dark Horse Comics', 'George Lucas', 'Hanna-Barbera', 'HarperCollins', 'IDW Publishing', 'Icon Comics', 'Image Comics', 'J. K. Rowling', 'J. R. R. Tolkien', 'Marvel Comics', 'Microsoft', 'NBC - Heroes', 'Rebellion', 'Shueisha', 'Sony Pictures', 'South Park', 'Star Trek', 'SyFy', 'Team Epic TV', 'Titan Books', 'Universal Studios', 'Wildstorm'])
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "T1__superhero_name" AS superhero_name,
          "T1__full_name" AS full_name,
          "__swan_ai_2" AS publisher
        FROM __swan_frame
        ORDER BY
          "T1__height_cm" DESC,
          "T1__superhero_name" NULLS LAST
        LIMIT 5
    """)
    return f4
