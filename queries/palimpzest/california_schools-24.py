"""SWAN 2.0 california_schools-24: the Palimpzest program.

The steps of queries/aisql/california_schools-24.sql in the order it writes them; each db.sem_* call is one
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
        FROM satscores AS D
        INNER JOIN s
          ON s.District = D.dname
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          SUBSTRING("s__Zip", 1, 3) IN ('926', '927', '928')
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "D__rtype" = 'D'
    """)
    f5 = db.sem_filter(f4, on='D__dname', into='__swan_ai_1', name='dname', question='Is this California school district in Orange County?')
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    f7 = db.sem_filter(f6, on='s__school_address', into='__swan_ai_2', name='school_address', question='Is this a public high school?')
    db.table('__swan_frame', f7)
    f8 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2"
    """)
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "s__DOC" IN ('54', '56')
    """)
    db.table('__swan_frame', f9)
    f10 = db.sql("""
        SELECT
          CAST(COUNT(DISTINCT CASE WHEN "s__DOC" = '54' THEN SUBSTRING("s__CDSCode", 1, 14) END) AS REAL) / NULLIF(
            COUNT(DISTINCT CASE WHEN "s__DOC" = '56' THEN SUBSTRING("s__CDSCode", 1, 14) END),
            0
          )
        FROM __swan_frame
    """)
    return f10
