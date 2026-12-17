"""SWAN 2.0 formula_1-06: the Palimpzest program.

The steps of queries/aisql/formula_1-06.sql in the order it writes them; each db.sem_* call is one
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
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "circuit_data__name" = 'Sepang International Circuit'
    """)
    f4 = db.sem_map(f3, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='What is the English Wikipedia URL of this Formula 1 circuit?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "races__year" AS year,
          "__swan_ai_1" AS url
        FROM __swan_frame
    """)
    return f5
