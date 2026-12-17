"""SWAN 2.0 california_schools-06: the Palimpzest program.

The steps of queries/aisql/california_schools-06.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          *,
          School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
        FROM schools
    """)
    db.table('s', f1)
    f2 = db.sql("""
        SELECT DISTINCT
          SUBSTRING(s.CDSCode, 1, 14) AS cds,
          s.Phone,
          s.school_address,
          CAST(T1.NumGE1500 AS REAL) / T1.NumTstTakr AS excellence_rate
        FROM satscores AS T1
        INNER JOIN s
          ON T1.cds = s.CDSCode
        WHERE
          T1.NumTstTakr >= 100 AND NOT T1.NumGE1500 IS NULL
    """)
    db.table('ranked', f2)
    f3 = db.sql("""
        SELECT
          ranked.cds AS "ranked__cds",
          ranked.Phone AS "ranked__Phone",
          ranked.school_address AS "ranked__school_address",
          ranked.excellence_rate AS "ranked__excellence_rate"
        FROM ranked
    """)
    f4 = db.sem_map(f3, on='ranked__school_address', into='__swan_ai_1', name='school_address', question='In which city is the school located?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          "ranked__Phone" AS Phone,
          "__swan_ai_1" AS City
        FROM __swan_frame
        ORDER BY
          "ranked__excellence_rate" DESC,
          "ranked__cds" NULLS LAST
        LIMIT 10
    """)
    return f5
