WITH f AS (SELECT *, 'School: ' || "School Name" || '; District: ' || "District Name" AS school_district FROM frpm), s AS (SELECT *, School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address FROM schools) SELECT COUNT(DISTINCT SUBSTRING(s.CDSCode, 1, 14)) FROM satscores AS T1 INNER JOIN s ON T1.cds = s.CDSCode INNER JOIN f ON f.CDSCode = s.CDSCode WHERE T1.AvgScrMath > 560 AND SEMANTIC('Context:
[school_district]: «' || f.school_district || '»


Claim: Is this a charter school? school_district') AND SEMANTIC('Context:
[school_district]: «' || f.school_district || '»


Claim: Is this school a directly funded charter school? school_district') AND SEMANTIC_STRING('Is this a magnet school, or does it offer a magnet program? school_address: ' || s.school_address || ' Answer with exactly one of the following labels, verbatim: ' || ARRAY_TO_STRING(['Yes', 'No'], ', ')) = 'No'
