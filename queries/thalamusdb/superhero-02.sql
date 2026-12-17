SELECT COUNT(DISTINCT T1.superhero_name) FROM superhero AS T1 WHERE NLFILTER(T1.superhero_name, 'Does this superhero have the superpower Super Strength?') AND T1.height_cm > 200
