"""SWAN 2.0 california_schools-10: the Palimpzest program.

The steps of queries/aisql/california_schools-10.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          dname
        FROM satscores
        WHERE
          rtype = 'D'
    """)
    db.table('districts', f1)
    f2 = db.sql("""
        SELECT
          D.dname AS "D__dname",
          T2.CDSCode AS "T2__CDSCode",
          T2.NCESDist AS "T2__NCESDist",
          T2.NCESSchool AS "T2__NCESSchool",
          T2.StatusType AS "T2__StatusType",
          T2.District AS "T2__District",
          T2.School AS "T2__School",
          T2.Street AS "T2__Street",
          T2.StreetAbr AS "T2__StreetAbr",
          T2.Zip AS "T2__Zip",
          T2.State AS "T2__State",
          T2.MailStreet AS "T2__MailStreet",
          T2.MailStrAbr AS "T2__MailStrAbr",
          T2.MailZip AS "T2__MailZip",
          T2.MailState AS "T2__MailState",
          T2.Phone AS "T2__Phone",
          T2.Ext AS "T2__Ext",
          T2.OpenDate AS "T2__OpenDate",
          T2.ClosedDate AS "T2__ClosedDate",
          T2.CharterNum AS "T2__CharterNum",
          T2.DOC AS "T2__DOC",
          T2.DOCType AS "T2__DOCType",
          T2.SOC AS "T2__SOC",
          T2.EILCode AS "T2__EILCode",
          T2.EILName AS "T2__EILName",
          T2.GSoffered AS "T2__GSoffered",
          T2.GSserved AS "T2__GSserved",
          T2.Virtual AS "T2__Virtual",
          T2.Latitude AS "T2__Latitude",
          T2.Longitude AS "T2__Longitude",
          T2.AdmFName1 AS "T2__AdmFName1",
          T2.AdmLName1 AS "T2__AdmLName1",
          T2.AdmEmail1 AS "T2__AdmEmail1",
          T2.AdmFName2 AS "T2__AdmFName2",
          T2.AdmLName2 AS "T2__AdmLName2",
          T2.AdmEmail2 AS "T2__AdmEmail2",
          T2.AdmFName3 AS "T2__AdmFName3",
          T2.AdmLName3 AS "T2__AdmLName3",
          T2.AdmEmail3 AS "T2__AdmEmail3",
          T2.LastUpdate AS "T2__LastUpdate",
          T1.cds AS "T1__cds",
          T1.rtype AS "T1__rtype",
          T1.sname AS "T1__sname",
          T1.dname AS "T1__dname",
          T1.enroll12 AS "T1__enroll12",
          T1.NumTstTakr AS "T1__NumTstTakr",
          T1.AvgScrRead AS "T1__AvgScrRead",
          T1.AvgScrMath AS "T1__AvgScrMath",
          T1.AvgScrWrite AS "T1__AvgScrWrite",
          T1.NumGE1500 AS "T1__NumGE1500"
        FROM districts AS D
        INNER JOIN schools AS T2
          ON T2.District = D.dname
        INNER JOIN satscores AS T1
          ON T1.cds = T2.CDSCode
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T1__NumTstTakr" >= 100
    """)
    f4 = db.sem_filter(f3, on='D__dname', into='__swan_ai_1', name='dname', question='Is this California school district in Orange County?')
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
          SUBSTRING("T2__CDSCode", 1, 14) AS cds,
          "T2__School" AS School,
          "T1__NumTstTakr" AS NumTstTakr
        FROM __swan_frame
    """)
    db.table('orange', f6)
    f7 = db.sql("""
        SELECT
          orange.School
        FROM orange
        ORDER BY
          orange.NumTstTakr DESC,
          orange.School NULLS LAST,
          orange.cds NULLS LAST
        LIMIT 1
    """)
    return f7
