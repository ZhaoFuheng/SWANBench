"""SWAN 2.0 formula_1-12: the Palimpzest program.

The steps of queries/aisql/formula_1-12.sql in the order it writes them; each db.sem_* call is one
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
          lapTimes.raceId AS "lapTimes__raceId",
          lapTimes.driverId AS "lapTimes__driverId",
          lapTimes.lap AS "lapTimes__lap",
          lapTimes.position AS "lapTimes__position",
          lapTimes.time AS "lapTimes__time",
          lapTimes.milliseconds AS "lapTimes__milliseconds",
          driver_data.driverId AS "driver_data__driverId",
          driver_data.driverRef AS "driver_data__driverRef",
          driver_data.number AS "driver_data__number",
          driver_data.forename AS "driver_data__forename",
          driver_data.surname AS "driver_data__surname",
          driver_data.driver AS "driver_data__driver"
        FROM lapTimes
        INNER JOIN driver_data
          ON driver_data.driverId = lapTimes.driverId
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "lapTimes__raceId" = 161
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "lapTimes__time" LIKE '1:27%'
    """)
    f5 = db.sem_map(f4, on='driver_data__driver', into='__swan_ai_1', name='driver', question='What is the English Wikipedia URL of this Formula 1 driver?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT DISTINCT
          "driver_data__forename" AS forename,
          "driver_data__surname" AS surname,
          "__swan_ai_1" AS url
        FROM __swan_frame
    """)
    return f6
