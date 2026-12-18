SELECT DISTINCT T1.superhero_name FROM superhero AS T1 WHERE NLFILTER(T1.superhero_name, 'Does this superhero have brown eyes?') AND T1.height_cm BETWEEN 170 AND 175
