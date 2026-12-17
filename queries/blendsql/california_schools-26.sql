WITH s AS (
  SELECT
    *,
    School || ', ' || MailStreet || ', ' || MailState || ' ' || MailZip AS mail_address
  FROM schools
)
SELECT
  COUNT(DISTINCT SUBSTRING(T1.cds, 1, 14))
FROM satscores AS T1
INNER JOIN s
  ON T1.cds = s.CDSCode
WHERE
  {{LLMMap('Is this mailing address in the city of Escondido, California?', s.mail_address)}} = TRUE AND T1.AvgScrRead + T1.AvgScrMath + T1.AvgScrWrite >= 1500
