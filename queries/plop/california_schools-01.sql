WITH f AS (SELECT *, 'School: ' || "School Name" || '; District: ' || "District Name" AS school_district FROM frpm) SELECT DISTINCT SUBSTRING(f.CDSCode, 1, 14) AS CDSCode, f."School Name" FROM f WHERE f."District Name" = 'Chula Vista Elementary' AND SEMANTIC('Context:
[school_district]: «' || f.school_district || '»


Claim: Is this a charter school? school_district') LIMIT 5
