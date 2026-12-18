SELECT COUNT(DISTINCT T1.superhero_name) FROM superhero AS T1 WHERE T1.weight_kg > 80 AND SEMANTIC('Context:
[superhero_name]: «' || T1.superhero_name || '»


Claim: Is this superhero male? superhero_name') AND SEMANTIC('Context:
[superhero_name]: «' || T1.superhero_name || '»


Claim: Is this superhero published by Marvel Comics? superhero_name') AND SEMANTIC('Context:
[superhero_name]: «' || T1.superhero_name || '»


Claim: Does this superhero have yellow eyes? superhero_name') AND SEMANTIC('Context:
[superhero_name]: «' || T1.superhero_name || '»


Claim: Does this superhero have the superpower Super Strength? superhero_name')
