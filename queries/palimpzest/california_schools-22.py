"""SWAN 2.0 california_schools-22: the Palimpzest program.

The steps of queries/aisql/california_schools-22.sql in the order it writes them; each db.sem_* call is one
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
          s.School,
          T1.AvgScrWrite,
          s.school_address,
          T1.NumGE1500
        FROM satscores AS T1
        INNER JOIN s
          ON T1.cds = s.CDSCode
        WHERE
          T1.NumGE1500 >= 100
    """)
    db.table('ranked', f2)
    f3 = db.sql("""
        SELECT
          ranked.cds AS "ranked__cds",
          ranked.School AS "ranked__School",
          ranked.AvgScrWrite AS "ranked__AvgScrWrite",
          ranked.school_address AS "ranked__school_address",
          ranked.NumGE1500 AS "ranked__NumGE1500"
        FROM ranked
    """)
    f4 = db.sem_map(f3, on='ranked__school_address', into='__swan_ai_1', name='school_address', question='In which city is the school located?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          "ranked__School" AS School,
          "ranked__AvgScrWrite" AS AvgScrWrite,
          "__swan_ai_1" AS City
        FROM __swan_frame
        ORDER BY
          "ranked__NumGE1500" DESC,
          "ranked__cds" NULLS LAST
        LIMIT 5
    """)
    return f5
