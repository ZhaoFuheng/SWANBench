WITH r AS (SELECT DISTINCT Player.player_name, Player.weight, pa.date AS record_date, pa.overall_rating FROM Player INNER JOIN Player_Attributes AS pa ON Player.player_api_id = pa.player_api_id WHERE SUBSTRING(pa.date, 1, 4) = '2010') SELECT AVG(r.overall_rating) FROM r WHERE SEMANTIC('Context:
[player_name]: «' || r.player_name || '»


Claim: Is this football player at least 190 cm tall? player_name')
