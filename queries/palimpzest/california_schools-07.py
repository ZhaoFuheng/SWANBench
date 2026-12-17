"""SWAN 2.0 california_schools-07: the Palimpzest program.

The steps of queries/aisql/california_schools-07.sql in the order it writes them; each db.sem_* call is one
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
          s.school_address AS "s__school_address",
          T2.cds AS "T2__cds",
          T2.rtype AS "T2__rtype",
          T2.sname AS "T2__sname",
          T2.dname AS "T2__dname",
          T2.enroll12 AS "T2__enroll12",
          T2.NumTstTakr AS "T2__NumTstTakr",
          T2.AvgScrRead AS "T2__AvgScrRead",
          T2.AvgScrMath AS "T2__AvgScrMath",
          T2.AvgScrWrite AS "T2__AvgScrWrite",
          T2.NumGE1500 AS "T2__NumGE1500"
        FROM s
        INNER JOIN satscores AS T2
          ON s.CDSCode = T2.cds
    """)
    f3 = db.sem_filter(f2, on='s__school_address', into='__swan_ai_1', name='school_address', question='Is the school located in Sacramento County, California?')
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
          "T2__NumTstTakr" < 100
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          COUNT(DISTINCT SUBSTRING("s__CDSCode", 1, 14))
        FROM __swan_frame
    """)
    return f6
