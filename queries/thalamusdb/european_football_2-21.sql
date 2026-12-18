SELECT DISTINCT Player.player_name FROM Player WHERE Player.weight = 187 AND NLFILTER(Player.player_name, 'Is this football player at least 193 cm tall?') LIMIT 10
