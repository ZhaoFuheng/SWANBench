"""SWAN 2.0 california_schools-16: the Palimpzest program.

The steps of queries/aisql/california_schools-16.sql in the order it writes them; each db.sem_* call is one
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
          f.school_district AS "f__school_district",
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
        FROM f
        INNER JOIN schools AS T2
          ON f.CDSCode = T2.CDSCode
    """)
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "f__District Name" = 'Stockton Unified'
    """)
    f4 = db.sem_classify(f3, on='f__school_district', into='__swan_ai_1', name='school_district', question='Is this a charter school?', labels=['Yes', 'No'])
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "f__School Name" AS "School Name",
          "T2__AdmEmail1" AS AdmEmail1,
          CASE WHEN "f__Enrollment (K-12)" < 300 THEN "__swan_ai_1" END AS is_charter
        FROM __swan_frame
    """)
    return f5
