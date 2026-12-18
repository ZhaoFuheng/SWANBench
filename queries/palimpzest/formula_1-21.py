"""SWAN 2.0 formula_1-21: the Palimpzest program.

The steps of queries/aisql/formula_1-21.sql in the order it writes them; each db.sem_* call is one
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
    f3 = db.sem_filter(f2, on='race_data__race', into='__swan_ai_1', name='race', question='Was this Formula 1 race held in November?')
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
          *
        FROM __swan_frame
        WHERE
          "race_data__year" = 2015
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          "race_data__raceId" AS raceId
        FROM __swan_frame
    """)
    db.table('november_races', f6)
    f7 = db.sql("""
        SELECT
          COUNT(
            DISTINCT drivers.forename || '|' || drivers.surname || '|' || CAST(results.raceId AS TEXT)
          )
        FROM november_races
        INNER JOIN results
          ON results.raceId = november_races.raceId
        INNER JOIN drivers
          ON drivers.driverId = results.driverId
        WHERE
          NOT results.time IS NULL
    """)
    return f7
