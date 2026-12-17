"""SWAN 2.0 formula_1-26: the Palimpzest program.

The steps of queries/aisql/formula_1-26.sql in the order it writes them; each db.sem_* call is one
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
          driverStandings.driverStandingsId AS "driverStandings__driverStandingsId",
          driverStandings.raceId AS "driverStandings__raceId",
          driverStandings.driverId AS "driverStandings__driverId",
          driverStandings.points AS "driverStandings__points",
          driverStandings.position AS "driverStandings__position",
          driverStandings.positionText AS "driverStandings__positionText",
          driverStandings.wins AS "driverStandings__wins",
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
        FROM driverStandings
        INNER JOIN races
          ON races.raceId = driverStandings.raceId
        INNER JOIN driver_data
          ON driver_data.driverId = driverStandings.driverId
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "races__year" >= 2000
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "driverStandings__position" = 1
    """)
    f5 = db.sem_map(f4, on='driver_data__driver', into='__swan_ai_1', name='driver', question='What is the nationality of this Formula 1 driver?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT DISTINCT
          "driver_data__forename" AS forename,
          "driver_data__surname" AS surname,
          "__swan_ai_1" AS nationality
        FROM __swan_frame
    """)
    return f6
