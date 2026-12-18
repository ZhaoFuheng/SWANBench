"""SWAN 2.0 formula_1-23: the Palimpzest program.

The steps of queries/aisql/formula_1-23.sql in the order it writes them; each db.sem_* call is one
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
          "race_data__year" = 1958
    """)
    f4 = db.sem_classify(f3, on='race_data__race', into='__swan_ai_1', name='race', question='In which month of the year was this Formula 1 race held?', labels=['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12'])
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          "race_data__name" AS name,
          "__swan_ai_1" AS month
        FROM __swan_frame
    """)
    db.table('race_month', f5)
    f6 = db.sql("""
        SELECT DISTINCT
          race_month.name
        FROM race_month
        WHERE
          race_month.month = (
            SELECT
              MIN(race_month.month)
            FROM race_month
          )
    """)
    return f6
