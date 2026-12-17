SELECT
  {{LLMMap('In which California county is this school district? Give the county name without the word County. Answer with the value only, without any other words.', D.dname, return_type='str')}} AS county,
  COUNT(DISTINCT SUBSTRING(T2.CDSCode, 1, 14)) AS n
FROM satscores AS D
INNER JOIN schools AS T2
  ON T2.District = D.dname
WHERE
  D.rtype = 'D' AND T2.StatusType = 'Closed'
GROUP BY
  county
ORDER BY
  n DESC,
  county NULLS LAST
LIMIT 1
