"""SWAN 2.0 formula_1-18: the Palimpzest program.

The steps of queries/aisql/formula_1-18.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          constructorStandings.constructorStandingsId AS "constructorStandings__constructorStandingsId",
          constructorStandings.raceId AS "constructorStandings__raceId",
          constructorStandings.constructorId AS "constructorStandings__constructorId",
          constructorStandings.points AS "constructorStandings__points",
          constructorStandings.position AS "constructorStandings__position",
          constructorStandings.positionText AS "constructorStandings__positionText",
          constructorStandings.wins AS "constructorStandings__wins",
          races.raceId AS "races__raceId",
          races.year AS "races__year",
          races.round AS "races__round",
          races.circuitId AS "races__circuitId",
          races.name AS "races__name",
          races.time AS "races__time",
          constructors.constructorId AS "constructors__constructorId",
          constructors.constructorRef AS "constructors__constructorRef",
          constructors.name AS "constructors__name"
        FROM constructorStandings
        INNER JOIN races
          ON races.raceId = constructorStandings.raceId
        INNER JOIN constructors
          ON constructors.constructorId = constructorStandings.constructorId
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "races__year" = 2009
    """)
    f3 = db.sem_map(f2, on='constructors__name', into='__swan_ai_1', name='name', question='What is the English Wikipedia URL of this Formula 1 constructor?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "constructors__name" AS name,
          "constructorStandings__points" AS points,
          "__swan_ai_1" AS url
        FROM __swan_frame
        ORDER BY
          "constructorStandings__points" DESC,
          "constructors__name" NULLS LAST,
          "races__name" NULLS LAST
        LIMIT 5
    """)
    return f4
