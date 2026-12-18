WITH bad AS (
  SELECT
    T1.superhero_name AS superhero_name
  FROM superhero AS T1
  WHERE
    T1.weight_kg > 100 AND {{LLMMap('Is the alignment of this superhero Bad?', T1.superhero_name)}} = TRUE
), bad_marvel AS (
  SELECT
    B.superhero_name AS superhero_name
  FROM bad AS B
  WHERE
    {{LLMMap('Is this superhero published by Marvel Comics?', B.superhero_name)}} = TRUE
)
SELECT
  CAST((
    SELECT
      COUNT(DISTINCT bad.superhero_name)
    FROM bad
  ) * 100.0 AS REAL) / (
    SELECT
      COUNT(DISTINCT S.superhero_name)
    FROM superhero AS S
    WHERE
      S.weight_kg > 100
  ) AS percentage,
  (
    SELECT
      COUNT(DISTINCT bad_marvel.superhero_name)
    FROM bad_marvel
  ) AS marvel
