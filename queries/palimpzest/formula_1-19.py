"""SWAN 2.0 formula_1-19: the Palimpzest program.

The steps of queries/aisql/formula_1-19.sql in the order it writes them; each db.sem_* call is one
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
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "driver_data__driverId" IN (
            SELECT
              qualifying.driverId
            FROM qualifying
            INNER JOIN races
              ON races.raceId = qualifying.raceId
            WHERE
              races.year = 2016
          )
    """)
    f4 = db.sem_filter(f3, on='driver_data__driver', into='__swan_ai_1', name='driver', question='Is this Formula 1 driver Finnish?')
    f5 = db.sem_filter(f4, on='driver_data__driver', into='__swan_ai_2', name='driver', question='Is this Formula 1 driver Danish?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_1" OR "__swan_ai_2"
          )
    """)
    f7 = db.sem_map(f6, on='driver_data__driver', into='__swan_ai_3', name='driver', question='What is the three-letter abbreviated code of this Formula 1 driver?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT DISTINCT
          "driver_data__forename" AS forename,
          "driver_data__surname" AS surname,
          "__swan_ai_3" AS code
        FROM __swan_frame
    """)
    return f8
