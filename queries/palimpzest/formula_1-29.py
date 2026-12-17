"""SWAN 2.0 formula_1-29: the Palimpzest program.

The steps of queries/aisql/formula_1-29.sql in the order it writes them; each db.sem_* call is one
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
          *,
          circuits.name || ', ' || circuits.location AS circuit
        FROM circuits
    """)
    db.table('circuit_data', f2)
    f3 = db.sql("""
        SELECT
          race_data.raceId AS "race_data__raceId",
          race_data.year AS "race_data__year",
          race_data.round AS "race_data__round",
          race_data.circuitId AS "race_data__circuitId",
          race_data.name AS "race_data__name",
          race_data.time AS "race_data__time",
          race_data.race AS "race_data__race",
          circuit_data.circuitId AS "circuit_data__circuitId",
          circuit_data.circuitRef AS "circuit_data__circuitRef",
          circuit_data.name AS "circuit_data__name",
          circuit_data.location AS "circuit_data__location",
          circuit_data.alt AS "circuit_data__alt",
          circuit_data.circuit AS "circuit_data__circuit"
        FROM race_data
        INNER JOIN circuit_data
          ON circuit_data.circuitId = race_data.circuitId
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "race_data__year" >= 2000
    """)
    f5 = db.sem_filter(f4, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='Is this Formula 1 circuit north of the equator?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f7 = db.sem_filter(f6, on='circuit_data__circuit', into='__swan_ai_2', name='circuit', question='Is this Formula 1 circuit outside the USA?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    f9 = db.sem_filter(f8, on='circuit_data__circuit', into='__swan_ai_3', name='circuit', question='Is this Formula 1 circuit west of the prime meridian?')
    db.table('__swan_frame', f9)
    f10 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    f11 = db.sem_filter(f10, on='race_data__race', into='__swan_ai_4', name='race', question='Was this Formula 1 race held in June?')
    db.table('__swan_frame', f11)
    f12 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_4"
    """)
    db.table('__swan_frame', f12)
    f13 = db.sql("""
        SELECT DISTINCT
          "race_data__year" AS year,
          "race_data__name" AS name
        FROM __swan_frame
    """)
    return f13
