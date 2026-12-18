WITH f AS (SELECT *, 'School: ' || "School Name" || '; District: ' || "District Name" AS school_district FROM frpm), s AS (SELECT *, School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address FROM schools) SELECT COUNT(DISTINCT SUBSTRING(s.CDSCode, 1, 14)) FROM s INNER JOIN satscores AS T2 ON s.CDSCode = T2.cds INNER JOIN f ON s.CDSCode = f.CDSCode WHERE T2.NumTstTakr BETWEEN 100 AND 250 AND SEMANTIC_STRING('Is this a magnet school, or does it offer a magnet program? school_address: ' || s.school_address || ' Answer with exactly one of the following labels, verbatim: ' || ARRAY_TO_STRING(['Yes', 'No'], ', ')) = 'No' AND SEMANTIC('Context:
[school_district]: «' || f.school_district || '»


Claim: Is this a charter school? school_district') AND SEMANTIC('Context:
[school_district]: «' || f.school_district || '»


Claim: Is this school a directly funded charter school? school_district') AND SEMANTIC('Context:
[school_address]: «' || s.school_address || '»


Claim: Is the school located in Los Angeles County, California? school_address')
