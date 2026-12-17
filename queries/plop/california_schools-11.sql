WITH f AS (SELECT *, 'School: ' || "School Name" || '; District: ' || "District Name" AS school_district FROM frpm), s AS (SELECT *, School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address FROM schools) SELECT DISTINCT T1.sname, SEMANTIC_STRING('What is the charter funding type of the school? school_district: ' || f.school_district || ' Answer with exactly one of the following labels, verbatim: ' || ARRAY_TO_STRING(['Directly funded', 'Locally funded'], ', ')) AS FundingType FROM satscores AS T1 INNER JOIN s ON T1.cds = s.CDSCode INNER JOIN f ON f.CDSCode = s.CDSCode WHERE T1.AvgScrMath > 400 AND SEMANTIC('Context:
[school_district]: «' || f.school_district || '»


Claim: Is this a charter school? school_district') AND SEMANTIC_STRING('Is this a magnet school, or does it offer a magnet program? school_address: ' || s.school_address || ' Answer with exactly one of the following labels, verbatim: ' || ARRAY_TO_STRING(['Yes', 'No'], ', ')) = 'No' AND SEMANTIC('Context:
[school_address]: «' || s.school_address || '»


Claim: Is the school located in Riverside County, California? school_address')
