SELECT DISTINCT T1.superhero_name FROM superhero AS T1 WHERE NLFILTER(T1.superhero_name, 'Is this superhero of the Alien race?') LIMIT 5
