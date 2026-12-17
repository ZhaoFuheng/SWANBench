"""SWAN 2.0 california_schools-29: the Palimpzest program.

The steps of queries/aisql/california_schools-29.sql in the order it writes them; each db.sem_* call is one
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
        SELECT
          T1.CDSCode AS "T1__CDSCode",
          T1."Academic Year" AS "T1__Academic Year",
          T1."District Code" AS "T1__District Code",
          T1."School Code" AS "T1__School Code",
          T1."District Name" AS "T1__District Name",
          T1."School Name" AS "T1__School Name",
          T1."District Type" AS "T1__District Type",
          T1."School Type" AS "T1__School Type",
          T1."NSLP Provision Status" AS "T1__NSLP Provision Status",
          T1.IRC AS "T1__IRC",
          T1."Low Grade" AS "T1__Low Grade",
          T1."High Grade" AS "T1__High Grade",
          T1."Enrollment (K-12)" AS "T1__Enrollment (K-12)",
          T1."Free Meal Count (K-12)" AS "T1__Free Meal Count (K-12)",
          T1."Percent (%) Eligible Free (K-12)" AS "T1__Percent (%) Eligible Free (K-12)",
          T1."FRPM Count (K-12)" AS "T1__FRPM Count (K-12)",
          T1."Percent (%) Eligible FRPM (K-12)" AS "T1__Percent (%) Eligible FRPM (K-12)",
          T1."Enrollment (Ages 5-17)" AS "T1__Enrollment (Ages 5-17)",
          T1."Free Meal Count (Ages 5-17)" AS "T1__Free Meal Count (Ages 5-17)",
          T1."Percent (%) Eligible Free (Ages 5-17)" AS "T1__Percent (%) Eligible Free (Ages 5-17)",
          T1."FRPM Count (Ages 5-17)" AS "T1__FRPM Count (Ages 5-17)",
          T1."Percent (%) Eligible FRPM (Ages 5-17)" AS "T1__Percent (%) Eligible FRPM (Ages 5-17)",
          T1."2013-14 CALPADS Fall 1 Certification Status" AS "T1__2013-14 CALPADS Fall 1 Certification Status",
          s.CDSCode AS "s__CDSCode",
          s.NCESDist AS "s__NCESDist",
          s.NCESSchool AS "s__NCESSchool",
          s.StatusType AS "s__StatusType",
          s.District AS "s__District",
          s.School AS "s__School",
          s.Street AS "s__Street",
          s.StreetAbr AS "s__StreetAbr",
          s.Zip AS "s__Zip",
          s.State AS "s__State",
          s.MailStreet AS "s__MailStreet",
          s.MailStrAbr AS "s__MailStrAbr",
          s.MailZip AS "s__MailZip",
          s.MailState AS "s__MailState",
          s.Phone AS "s__Phone",
          s.Ext AS "s__Ext",
          s.OpenDate AS "s__OpenDate",
          s.ClosedDate AS "s__ClosedDate",
          s.CharterNum AS "s__CharterNum",
          s.DOC AS "s__DOC",
          s.DOCType AS "s__DOCType",
          s.SOC AS "s__SOC",
          s.EILCode AS "s__EILCode",
          s.EILName AS "s__EILName",
          s.GSoffered AS "s__GSoffered",
          s.GSserved AS "s__GSserved",
          s.Virtual AS "s__Virtual",
          s.Latitude AS "s__Latitude",
          s.Longitude AS "s__Longitude",
          s.AdmFName1 AS "s__AdmFName1",
          s.AdmLName1 AS "s__AdmLName1",
          s.AdmEmail1 AS "s__AdmEmail1",
          s.AdmFName2 AS "s__AdmFName2",
          s.AdmLName2 AS "s__AdmLName2",
          s.AdmEmail2 AS "s__AdmEmail2",
          s.AdmFName3 AS "s__AdmFName3",
          s.AdmLName3 AS "s__AdmLName3",
          s.AdmEmail3 AS "s__AdmEmail3",
          s.LastUpdate AS "s__LastUpdate",
          s.school_address AS "s__school_address"
        FROM frpm AS T1
        INNER JOIN s
          ON T1.CDSCode = s.CDSCode
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "s__Zip" LIKE '945%'
    """)
    f4 = db.sem_filter(f3, on='s__school_address', into='__swan_ai_1', name='school_address', question='Is this a State Special School run by the California Department of Education?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f6 = db.sem_filter(f5, on='s__school_address', into='__swan_ai_2', name='school_address', question='Is the school located in the city of Fremont, California?')
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T1__Academic Year" = '2014-2015'
    """)
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT DISTINCT
          "T1__Enrollment (Ages 5-17)" AS "Enrollment (Ages 5-17)"
        FROM __swan_frame
    """)
    return f9
