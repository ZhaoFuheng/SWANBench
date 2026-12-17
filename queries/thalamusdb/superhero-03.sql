SELECT DISTINCT T1.superhero_name FROM superhero AS T1 WHERE T1.height_cm > 180 AND NLFILTER(T1.superhero_name, 'Does this superhero have blue eyes?') LIMIT 10
