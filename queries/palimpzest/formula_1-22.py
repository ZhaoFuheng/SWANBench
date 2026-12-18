"""SWAN 2.0 formula_1-22: the Palimpzest program.

The steps of queries/aisql/formula_1-22.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          *,
          drivers.forename || ' ' || drivers.surname AS driver
        FROM drivers
    """)
    db.table('driver_data', f1)
    f2 = db.sql("""
        SELECT
          results.resultId AS "results__resultId",
          results.raceId AS "results__raceId",
          results.driverId AS "results__driverId",
          results.constructorId AS "results__constructorId",
          results.number AS "results__number",
          results.grid AS "results__grid",
          results.position AS "results__position",
          results.positionText AS "results__positionText",
          results.positionOrder AS "results__positionOrder",
          results.points AS "results__points",
          results.laps AS "results__laps",
          results.time AS "results__time",
          results.milliseconds AS "results__milliseconds",
          results.fastestLap AS "results__fastestLap",
          results.rank AS "results__rank",
          results.fastestLapTime AS "results__fastestLapTime",
          results.fastestLapSpeed AS "results__fastestLapSpeed",
          results.statusId AS "results__statusId",
          races.raceId AS "races__raceId",
          races.year AS "races__year",
          races.round AS "races__round",
          races.circuitId AS "races__circuitId",
          races.name AS "races__name",
          races.time AS "races__time",
          driver_data.driverId AS "driver_data__driverId",
          driver_data.driverRef AS "driver_data__driverRef",
          driver_data.number AS "driver_data__number",
          driver_data.forename AS "driver_data__forename",
          driver_data.surname AS "driver_data__surname",
          driver_data.driver AS "driver_data__driver"
        FROM results
        INNER JOIN races
          ON races.raceId = results.raceId
        INNER JOIN driver_data
          ON driver_data.driverId = results.driverId
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "races__year" >= 2014
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          NOT "results__fastestLapSpeed" IS NULL
    """)
    f5 = db.sem_filter(f4, on='driver_data__driver', into='__swan_ai_1', name='driver', question='Is this Formula 1 driver German?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          "driver_data__forename" AS forename,
          "driver_data__surname" AS surname,
          CAST("results__fastestLapSpeed" AS REAL) AS speed
        FROM __swan_frame
        ORDER BY
          speed DESC,
          "driver_data__forename" NULLS LAST,
          "driver_data__surname" NULLS LAST
        LIMIT 1
    """)
    return f7
