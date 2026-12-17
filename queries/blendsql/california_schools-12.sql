WITH f AS (
  SELECT
    *,
    'School: ' || "School Name" || '; District: ' || "District Name" AS school_district
  FROM frpm
), s AS (
  SELECT
    *,
    School || ', ' || Street || ', ' || State || ' ' || Zip AS school_address
  FROM schools
)
SELECT DISTINCT
  f."School Name",
  s.Street,
  {{LLMMap('In which city is the school located? Answer with the value only, without any other words.', s.school_address, return_type='str')}} AS City,
  s.Zip,
  s.State
FROM f
INNER JOIN s
  ON f.CDSCode = s.CDSCode
WHERE
  f."School Type" = 'High Schools (Public)'
  AND f."FRPM Count (Ages 5-17)" > 800
  AND {{LLMMap('What is the educational option type of the school?', f.school_district, options=('Alternative School of Choice', 'Community Day School', 'Continuation School', 'County Community School', 'District Special Education Consortia School', 'Home and Hospital', 'Juvenile Court School', 'Opportunity School', 'Special Education School', 'State Special School', 'Traditional'), return_type='str')}} = 'Traditional'
  AND {{LLMMap('Is this a charter school?', f.school_district, options=('Yes', 'No'), return_type='str')}} = 'No'
  AND {{LLMMap('Is the school located in Monterey County, California?', s.school_address)}} = TRUE
