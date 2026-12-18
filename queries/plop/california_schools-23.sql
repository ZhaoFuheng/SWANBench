WITH s AS (SELECT *, School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address FROM schools) SELECT CAST(COUNT(DISTINCT SUBSTRING(s.CDSCode, 1, 14)) AS DOUBLE) / 12 FROM s WHERE s.DOC = '56' AND SEMANTIC('Context:
[school_address]: «' || s.school_address || '»


Claim: Is the school located in Los Angeles County, California? school_address') AND SUBSTRING(s.OpenDate, 1, 4) = '2004'
