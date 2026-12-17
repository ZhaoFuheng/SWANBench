"""SWAN 2.0 formula_1-04: the Palimpzest program.

The steps of queries/aisql/formula_1-04.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          *,
          circuits.name || ', ' || circuits.location AS circuit
        FROM circuits
    """)
    db.table('circuit_data', f1)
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
          circuit_data.circuitId AS "circuit_data__circuitId",
          circuit_data.circuitRef AS "circuit_data__circuitRef",
          circuit_data.name AS "circuit_data__name",
          circuit_data.location AS "circuit_data__location",
          circuit_data.alt AS "circuit_data__alt",
          circuit_data.circuit AS "circuit_data__circuit",
          drivers.driverId AS "drivers__driverId",
          drivers.driverRef AS "drivers__driverRef",
          drivers.number AS "drivers__number",
          drivers.forename AS "drivers__forename",
          drivers.surname AS "drivers__surname"
        FROM results
        INNER JOIN races
          ON races.raceId = results.raceId
        INNER JOIN circuit_data
          ON circuit_data.circuitId = races.circuitId
        INNER JOIN drivers
          ON drivers.driverId = results.driverId
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "races__year" >= 2010
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          NOT "results__time" IS NULL
    """)
    f5 = db.sem_filter(f4, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='Is this Formula 1 circuit in Spain?')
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
          COUNT(
            DISTINCT "drivers__forename" || '|' || "drivers__surname" || '|' || CAST("results__raceId" AS TEXT)
          )
        FROM __swan_frame
    """)
    return f7
