"""SWAN 2.0 formula_1-24: the Palimpzest program.

The steps of queries/aisql/formula_1-24.sql in the order it writes them; each db.sem_* call is one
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
          "race_data__year" < 2000
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "race_data__raceId" IN (
            SELECT
              results.raceId
            FROM results
          )
    """)
    f5 = db.sem_map(f4, on='race_data__race', into='__swan_ai_1', name='race', question='On what date was this Formula 1 race held?', suffix=' Answer with the date only, in YYYY-MM-DD format.')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          "race_data__name" AS name,
          "__swan_ai_1" AS date
        FROM __swan_frame
        ORDER BY
          "race_data__year" DESC,
          "race_data__round" DESC
        LIMIT 5
    """)
    return f6
