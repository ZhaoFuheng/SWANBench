"""SWAN 2.0 california_schools-12: the Palimpzest program.

The steps of queries/aisql/california_schools-12.sql in the order it writes them; each db.sem_* call is one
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
          *,
          School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
        FROM schools
    """)
    db.table('s', f2)
    f3 = db.sql("""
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
        FROM f
        INNER JOIN s
          ON f.CDSCode = s.CDSCode
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "f__School Type" = 'High Schools (Public)'
    """)
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "f__FRPM Count (Ages 5-17)" > 800
    """)
    f6 = db.sem_classify(f5, on='f__school_district', into='__swan_ai_1', name='school_district', question='What is the educational option type of the school?', labels=['Alternative School of Choice', 'Community Day School', 'Continuation School', 'County Community School', 'District Special Education Consortia School', 'Home and Hospital', 'Juvenile Court School', 'Opportunity School', 'Special Education School', 'State Special School', 'Traditional'])
    db.table('__swan_frame', f6)
    f7 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1" = 'Traditional'
    """)
    f8 = db.sem_classify(f7, on='f__school_district', into='__swan_ai_2', name='school_district', question='Is this a charter school?', labels=['Yes', 'No'])
    db.table('__swan_frame', f8)
    f9 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_2" = 'No'
    """)
    f10 = db.sem_filter(f9, on='s__school_address', into='__swan_ai_3', name='school_address', question='Is the school located in Monterey County, California?')
    db.table('__swan_frame', f10)
    f11 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_3"
    """)
    f12 = db.sem_map(f11, on='s__school_address', into='__swan_ai_4', name='school_address', question='In which city is the school located?', suffix=' Answer with the value only, without any other words.')
    db.table('__swan_frame', f12)
    f13 = db.sql("""
        SELECT DISTINCT
          "f__School Name" AS "School Name",
          "s__Street" AS Street,
          "__swan_ai_4" AS City,
          "s__Zip" AS Zip,
          "s__State" AS State
        FROM __swan_frame
    """)
    return f13
