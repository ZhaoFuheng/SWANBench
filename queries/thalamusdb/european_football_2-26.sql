SELECT DISTINCT Player.player_name FROM Player WHERE Player.weight < 130 AND NLFILTER(Player.player_name, 'Is this football player shorter than 170 cm?')
