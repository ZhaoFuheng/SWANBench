"""SWAN 2.0 california_schools-25: the Palimpzest program.

The steps of queries/aisql/california_schools-25.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          D.cds AS "D__cds",
          D.rtype AS "D__rtype",
          D.sname AS "D__sname",
          D.dname AS "D__dname",
          D.enroll12 AS "D__enroll12",
          D.NumTstTakr AS "D__NumTstTakr",
          D.AvgScrRead AS "D__AvgScrRead",
          D.AvgScrMath AS "D__AvgScrMath",
          D.AvgScrWrite AS "D__AvgScrWrite",
          D.NumGE1500 AS "D__NumGE1500",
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
          T2.LastUpdate AS "T2__LastUpdate"
        FROM satscores AS D
        INNER JOIN schools AS T2
          ON T2.District = D.dname
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "D__rtype" = 'D'
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "T2__StatusType" = 'Closed'
    """)
    f4 = db.sem_map(f3, on='D__dname', into='__swan_ai_1', name='dname', question='In which California county is this school district? Give the county name without the word County.', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          "__swan_ai_1" AS county,
          COUNT(DISTINCT SUBSTRING("T2__CDSCode", 1, 14)) AS n
        FROM __swan_frame
        GROUP BY
          county
        ORDER BY
          n DESC,
          county NULLS LAST
        LIMIT 1
    """)
    return f5
