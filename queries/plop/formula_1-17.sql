WITH circuit_data AS (SELECT *, circuits.name || ', ' || circuits.location AS circuit FROM circuits) SELECT DISTINCT circuit_data.name FROM circuit_data WHERE (SEMANTIC('Context:
[circuit]: «' || circuit_data.circuit || '»


Claim: Is this Formula 1 circuit in the southern hemisphere? circuit') OR SEMANTIC('Context:
[circuit]: «' || circuit_data.circuit || '»


Claim: Is this Formula 1 circuit west of 30 degrees west longitude? circuit')) AND SEMANTIC('Context:
[circuit]: «' || circuit_data.circuit || '»


Claim: Is this Formula 1 circuit outside the USA? circuit')
