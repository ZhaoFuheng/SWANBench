SELECT
  CAST(COUNT(DISTINCT T1.superhero_name) * 100.0 AS REAL) / (
    SELECT
      COUNT(DISTINCT S.superhero_name)
    FROM superhero AS S
    WHERE
      S.height_cm > 200
  )
FROM superhero AS T1
WHERE
  T1.height_cm > 200 AND {{LLMMap('Is this superhero published by Marvel Comics?', T1.superhero_name)}} = TRUE AND (
    {{LLMMap('Does this superhero have the superpower Super Strength?', T1.superhero_name)}} = TRUE OR {{LLMMap('Does this superhero have the superpower Invulnerability?', T1.superhero_name)}} = TRUE
  )
