"""SWAN 2.0 california_schools-01: the Palimpzest program.

The steps of queries/aisql/california_schools-01.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          *,
          'School: ' || "School Name" || '; District: ' || "District Name" AS school_district
        FROM frpm
    """)
    db.table('f', f1)
    f2 = db.sql("""
        SELECT
          f.CDSCode AS "f__CDSCode",
          f."Academic Year" AS "f__Academic Year",
          f."District Code" AS "f__District Code",
          f."School Code" AS "f__School Code",
          f."District Name" AS "f__District Name",
          f."School Name" AS "f__School Name",
          f."District Type" AS "f__District Type",
          f."School Type" AS "f__School Type",
          f."NSLP Provision Status" AS "f__NSLP Provision Status",
          f.IRC AS "f__IRC",
          f."Low Grade" AS "f__Low Grade",
          f."High Grade" AS "f__High Grade",
          f."Enrollment (K-12)" AS "f__Enrollment (K-12)",
          f."Free Meal Count (K-12)" AS "f__Free Meal Count (K-12)",
          f."Percent (%) Eligible Free (K-12)" AS "f__Percent (%) Eligible Free (K-12)",
          f."FRPM Count (K-12)" AS "f__FRPM Count (K-12)",
          f."Percent (%) Eligible FRPM (K-12)" AS "f__Percent (%) Eligible FRPM (K-12)",
          f."Enrollment (Ages 5-17)" AS "f__Enrollment (Ages 5-17)",
          f."Free Meal Count (Ages 5-17)" AS "f__Free Meal Count (Ages 5-17)",
          f."Percent (%) Eligible Free (Ages 5-17)" AS "f__Percent (%) Eligible Free (Ages 5-17)",
          f."FRPM Count (Ages 5-17)" AS "f__FRPM Count (Ages 5-17)",
          f."Percent (%) Eligible FRPM (Ages 5-17)" AS "f__Percent (%) Eligible FRPM (Ages 5-17)",
          f."2013-14 CALPADS Fall 1 Certification Status" AS "f__2013-14 CALPADS Fall 1 Certification Status",
          f.school_district AS "f__school_district"
        FROM f
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "f__District Name" = 'Chula Vista Elementary'
    """)
    f4 = db.sem_filter(f3, on='f__school_district', into='__swan_ai_1', name='school_district', question='Is this a charter school?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT DISTINCT
          SUBSTRING("f__CDSCode", 1, 14) AS CDSCode,
          "f__School Name" AS "School Name"
        FROM __swan_frame
        LIMIT 5
    """)
    return f6
