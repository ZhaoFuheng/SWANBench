"""SWAN 2.0 formula_1-28: the Palimpzest program.

The steps of queries/aisql/formula_1-28.sql in the order it writes them; each db.sem_* call is one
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
          "race_data__year" BETWEEN 1990 AND 1999
    """)
    f4 = db.sem_filter(f3, on='race_data__race', into='__swan_ai_1', name='race', question='Was this Formula 1 race held in June, July or August?')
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
        SELECT
          "race_data__circuitId" AS circuitId,
          "race_data__year" AS year
        FROM __swan_frame
    """)
    db.table('summer_races', f6)
    f7 = db.sql("""
        SELECT DISTINCT
          circuits.name
        FROM circuits
        INNER JOIN summer_races AS early
          ON early.circuitId = circuits.circuitId
        INNER JOIN summer_races AS late
          ON late.circuitId = circuits.circuitId
        WHERE
          early.year BETWEEN 1990 AND 1994 AND late.year BETWEEN 1995 AND 1999
    """)
    return f7
