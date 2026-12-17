"""SWAN 2.0 formula_1-20: the Palimpzest program.

The steps of queries/aisql/formula_1-20.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          *,
          CAST(races.year AS TEXT) || ' ' || races.name AS race
        FROM races
    """)
    db.table('race_data', f1)
    f2 = db.sql("""
        SELECT
          race_data.raceId AS "race_data__raceId",
          race_data.year AS "race_data__year",
          race_data.round AS "race_data__round",
          race_data.circuitId AS "race_data__circuitId",
          race_data.name AS "race_data__name",
          race_data.time AS "race_data__time",
          race_data.race AS "race_data__race"
        FROM race_data
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "race_data__year" = 2017
    """)
    f4 = db.sem_map(f3, on='race_data__race', into='__swan_ai_1', name='race', question='What is the English Wikipedia URL of this Formula 1 race?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "race_data__name" AS name,
          "__swan_ai_1" AS url
        FROM __swan_frame
    """)
    return f5
