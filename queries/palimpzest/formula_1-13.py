"""SWAN 2.0 formula_1-13: the Palimpzest program.

The steps of queries/aisql/formula_1-13.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          races.name AS race_name,
          drivers.forename,
          drivers.surname,
          drivers.forename || ' ' || drivers.surname AS driver,
          CAST(results.fastestLapSpeed AS REAL) AS speed
        FROM results
        INNER JOIN races
          ON races.raceId = results.raceId
        INNER JOIN drivers
          ON drivers.driverId = results.driverId
        WHERE
          races.year = 2015 AND NOT results.fastestLapSpeed IS NULL
    """)
    db.table('fastest', f1)
    f2 = db.sql("""
        SELECT
          fastest.race_name AS "fastest__race_name",
          fastest.forename AS "fastest__forename",
          fastest.surname AS "fastest__surname",
          fastest.driver AS "fastest__driver",
          fastest.speed AS "fastest__speed"
        FROM fastest
    """)
    f3 = db.sem_map(f2, on='fastest__driver', into='__swan_ai_1', name='driver', question='What is the nationality of this Formula 1 driver?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "fastest__race_name" AS race_name,
          "fastest__forename" AS forename,
          "fastest__surname" AS surname,
          "__swan_ai_1" AS nationality
        FROM __swan_frame
        ORDER BY
          "fastest__speed" DESC,
          "fastest__race_name" NULLS LAST,
          "fastest__forename" NULLS LAST,
          "fastest__surname" NULLS LAST
        LIMIT 5
    """)
    return f4
