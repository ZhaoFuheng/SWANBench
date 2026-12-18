"""SWAN 2.0 formula_1-07: the Palimpzest program.

The steps of queries/aisql/formula_1-07.sql in the order it writes them; each db.sem_* call is one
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
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "circuit_data__circuitId" IN (
            SELECT
              races.circuitId
            FROM races
          )
    """)
    f4 = db.sem_filter(f3, on='circuit_data__circuit', into='__swan_ai_1', name='circuit', question='Is this Formula 1 circuit east of the prime meridian?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f6 = db.sem_filter(f5, on='circuit_data__circuit', into='__swan_ai_2', name='circuit', question='Is this Formula 1 circuit north of 45 degrees latitude?')
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    f8 = db.sem_filter(f7, on='circuit_data__circuit', into='__swan_ai_3', name='circuit', question='Is this Formula 1 circuit outside Germany?')
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    db.table('__swan_frame', f9)
    f10 = db.sql("""
        SELECT DISTINCT
          "circuit_data__name" AS name
        FROM __swan_frame
    """)
    return f10
