"""SWAN 2.0 formula_1-08: the Palimpzest program.

The steps of queries/aisql/formula_1-08.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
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
          constructors.constructorId AS "constructors__constructorId",
          constructors.constructorRef AS "constructors__constructorRef",
          constructors.name AS "constructors__name",
          drivers.driverId AS "drivers__driverId",
          drivers.driverRef AS "drivers__driverRef",
          drivers.number AS "drivers__number",
          drivers.forename AS "drivers__forename",
          drivers.surname AS "drivers__surname"
        FROM results
        INNER JOIN races
          ON races.raceId = results.raceId
        INNER JOIN constructors
          ON constructors.constructorId = results.constructorId
        INNER JOIN drivers
          ON drivers.driverId = results.driverId
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "races__year" = 2008
    """)
    f3 = db.sem_map(f2, on='constructors__name', into='__swan_ai_1', name='name', question='What is the nationality of this Formula 1 constructor?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          CASE WHEN NOT "results__time" IS NULL THEN "__swan_ai_1" END AS constructor_nationality,
          COUNT(
            DISTINCT "drivers__forename" || '|' || "drivers__surname" || '|' || CAST("results__raceId" AS TEXT)
          ) AS results
        FROM __swan_frame
        GROUP BY
          constructor_nationality
    """)
    return f4
