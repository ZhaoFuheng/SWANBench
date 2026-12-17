"""SWAN 2.0 superhero-09: the Palimpzest program.

The steps of queries/aisql/superhero-09.sql in the order it writes them; each db.sem_* call is one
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
          "T1__superhero_name" = 'Blue Beetle II'
    """)
    f3 = db.sem_classify(f2, on='T1__superhero_name', into='__swan_ai_1', name='superhero_name', question='Which publisher publishes this superhero?', labels=['ABC Studios', 'DC Comics', 'Dark Horse Comics', 'George Lucas', 'Hanna-Barbera', 'HarperCollins', 'IDW Publishing', 'Icon Comics', 'Image Comics', 'J. K. Rowling', 'J. R. R. Tolkien', 'Marvel Comics', 'Microsoft', 'NBC - Heroes', 'Rebellion', 'Shueisha', 'Sony Pictures', 'South Park', 'Star Trek', 'SyFy', 'Team Epic TV', 'Titan Books', 'Universal Studios', 'Wildstorm'])
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT DISTINCT
          "__swan_ai_1"
        FROM __swan_frame
    """)
    return f4
