"""SWAN 2.0 formula_1-02: the Palimpzest program.

The steps of queries/aisql/formula_1-02.sql in the order it writes them; each db.sem_* call is one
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
          circuit_data.circuit AS "circuit_data__circuit"
        FROM circuit_data
    """)
    f3 = db.sem_filter(f2, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='Is this Formula 1 circuit in Germany?')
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
          "circuit_data__circuitId" AS circuitId
        FROM __swan_frame
    """)
    f6 = db.sql("""
        SELECT DISTINCT
          races.year,
          races.name
        FROM races
        WHERE
          races.circuitId IN ('{{f5}}')
        LIMIT 5
    """, f5=db.column(f5))
    return f6
