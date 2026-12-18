"""SWAN 2.0 california_schools-18: the Palimpzest program.

The steps of queries/aisql/california_schools-18.sql in the order it writes them; each db.sem_* call is one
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
          T1.cds AS "T1__cds",
          T1.rtype AS "T1__rtype",
          T1.sname AS "T1__sname",
          T1.dname AS "T1__dname",
          T1.enroll12 AS "T1__enroll12",
          T1.NumTstTakr AS "T1__NumTstTakr",
          T1.AvgScrRead AS "T1__AvgScrRead",
          T1.AvgScrMath AS "T1__AvgScrMath",
          T1.AvgScrWrite AS "T1__AvgScrWrite",
          T1.NumGE1500 AS "T1__NumGE1500",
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
        FROM satscores AS T1
        INNER JOIN s
          ON T1.cds = s.CDSCode
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T1__NumTstTakr" BETWEEN 150 AND 200
    """)
    f4 = db.sem_filter(f3, on='s__school_address', into='__swan_ai_1', name='school_address', question='Is the school located in Los Angeles County, California?')
    f5 = db.sem_filter(f4, on='s__school_address', into='__swan_ai_2', name='school_address', question='Is this a magnet school, or does it offer a magnet program?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_1" OR "__swan_ai_2"
          )
    """)
    f7 = db.sem_map(f6, on='s__school_address', into='__swan_ai_3', name='school_address', question='What is the website address of the school?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT DISTINCT
          "s__School" AS School,
          "__swan_ai_3" AS Website
        FROM __swan_frame
    """)
    return f8
