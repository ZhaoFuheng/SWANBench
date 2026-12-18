SELECT
  T1.superhero_name,
  T1.full_name,
  {{LLMMap('Which publisher publishes this superhero?', T1.superhero_name, options=('ABC Studios', 'DC Comics', 'Dark Horse Comics', 'George Lucas', 'Hanna-Barbera', 'HarperCollins', 'IDW Publishing', 'Icon Comics', 'Image Comics', 'J. K. Rowling', 'J. R. R. Tolkien', 'Marvel Comics', 'Microsoft', 'NBC - Heroes', 'Rebellion', 'Shueisha', 'Sony Pictures', 'South Park', 'Star Trek', 'SyFy', 'Team Epic TV', 'Titan Books', 'Universal Studios', 'Wildstorm'), return_type='str')}} AS publisher
FROM (
  SELECT DISTINCT
    S.superhero_name AS superhero_name,
    S.full_name AS full_name,
    S.height_cm AS height_cm
  FROM superhero AS S
  WHERE
    S.weight_kg BETWEEN 100 AND 200 AND NOT S.height_cm IS NULL
) AS T1
ORDER BY
  T1.height_cm DESC,
  T1.superhero_name NULLS LAST
LIMIT 5
