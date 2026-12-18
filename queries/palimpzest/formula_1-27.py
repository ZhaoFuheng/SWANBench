"""SWAN 2.0 formula_1-27: the Palimpzest program.

The steps of queries/aisql/formula_1-27.sql in the order it writes them; each db.sem_* call is one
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
          driver_data.driverId AS "driver_data__driverId",
          driver_data.driverRef AS "driver_data__driverRef",
          driver_data.number AS "driver_data__number",
          driver_data.forename AS "driver_data__forename",
          driver_data.surname AS "driver_data__surname",
          driver_data.driver AS "driver_data__driver"
        FROM driver_data
    """)
    f3 = db.sem_filter(f2, on='driver_data__driver', into='__swan_ai_1', name='driver', question='Is this Formula 1 driver Japanese?')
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
        SELECT DISTINCT
          "driver_data__forename" AS forename,
          "driver_data__surname" AS surname
        FROM __swan_frame
        LIMIT 5
    """)
    return f5
