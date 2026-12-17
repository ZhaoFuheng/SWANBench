"""SWAN 2.0 formula_1-17: the Palimpzest program.

The steps of queries/aisql/formula_1-17.sql in the order it writes them; each db.sem_* call is one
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
    f3 = db.sem_filter(f2, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='Is this Formula 1 circuit in the southern hemisphere?')
    f4 = db.sem_filter(f3, on='circuit_data__circuit', into='__swan_ai_2', name='circuit', question='Is this Formula 1 circuit west of 30 degrees west longitude?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_1" OR "__swan_ai_2"
          )
    """)
    f6 = db.sem_filter(f5, on='circuit_data__circuit', into='__swan_ai_3', name='circuit', question='Is this Formula 1 circuit outside the USA?')
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT DISTINCT
          "circuit_data__name" AS name
        FROM __swan_frame
    """)
    return f8
