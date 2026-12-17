SELECT COUNT(DISTINCT T1.superhero_name) FROM superhero AS T1 WHERE s'Does this superhero have the superpower Super Strength? {T1.superhero_name}' AND T1.height_cm > 200
