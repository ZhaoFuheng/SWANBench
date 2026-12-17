"""SWAN 2.0 formula_1-03: the Palimpzest program.

The steps of queries/aisql/formula_1-03.sql in the order it writes them; each db.sem_* call is one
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
          circuit_data.circuitId AS "circuit_data__circuitId",
          circuit_data.circuitRef AS "circuit_data__circuitRef",
          circuit_data.name AS "circuit_data__name",
          circuit_data.location AS "circuit_data__location",
          circuit_data.alt AS "circuit_data__alt",
          circuit_data.circuit AS "circuit_data__circuit",
          races.raceId AS "races__raceId",
          races.year AS "races__year",
          races.round AS "races__round",
          races.circuitId AS "races__circuitId",
          races.name AS "races__name",
          races.time AS "races__time"
        FROM circuit_data
        INNER JOIN races
          ON races.circuitId = circuit_data.circuitId
    """)
    f3 = db.sem_filter(f2, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='Is this Formula 1 circuit in North or South America?')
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
        SELECT
          *
        FROM __swan_frame
        WHERE
          "races__year" = 2010
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          COUNT(DISTINCT "races__name" || '|' || CAST("races__year" AS TEXT))
        FROM __swan_frame
    """)
    return f6
