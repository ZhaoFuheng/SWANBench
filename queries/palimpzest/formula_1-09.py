"""SWAN 2.0 formula_1-09: the Palimpzest program.

The steps of queries/aisql/formula_1-09.sql in the order it writes them; each db.sem_* call is one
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
    f3 = db.sem_filter(f2, on='driver_data__driver', into='__swan_ai_1', name='driver', question='Was this Formula 1 driver born in 1980 or later?')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f5 = db.sem_filter(f4, on='driver_data__driver', into='__swan_ai_2', name='driver', question='Is this Formula 1 driver British?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    f7 = db.sem_filter(f6, on='driver_data__driver', into='__swan_ai_3', name='driver', question='Does this Formula 1 driver have an official three-letter driver code?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT DISTINCT
          "driver_data__forename" AS forename,
          "driver_data__surname" AS surname
        FROM __swan_frame
    """)
    return f9
