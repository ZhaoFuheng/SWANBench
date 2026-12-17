"""SWAN 2.0 european_football_2-15: the Palimpzest program.

The steps of queries/aisql/european_football_2-15.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          Player.id AS "Player__id",
          Player.player_api_id AS "Player__player_api_id",
          Player.player_name AS "Player__player_name",
          Player.player_fifa_api_id AS "Player__player_fifa_api_id",
          Player.weight AS "Player__weight",
          pa.id AS "pa__id",
          pa.player_fifa_api_id AS "pa__player_fifa_api_id",
          pa.player_api_id AS "pa__player_api_id",
          pa.date AS "pa__date",
          pa.overall_rating AS "pa__overall_rating",
          pa.potential AS "pa__potential",
          pa.attacking_work_rate AS "pa__attacking_work_rate",
          pa.defensive_work_rate AS "pa__defensive_work_rate",
          pa.crossing AS "pa__crossing",
          pa.finishing AS "pa__finishing",
          pa.heading_accuracy AS "pa__heading_accuracy",
          pa.short_passing AS "pa__short_passing",
          pa.volleys AS "pa__volleys",
          pa.dribbling AS "pa__dribbling",
          pa.curve AS "pa__curve",
          pa.free_kick_accuracy AS "pa__free_kick_accuracy",
          pa.long_passing AS "pa__long_passing",
          pa.ball_control AS "pa__ball_control",
          pa.acceleration AS "pa__acceleration",
          pa.sprint_speed AS "pa__sprint_speed",
          pa.agility AS "pa__agility",
          pa.reactions AS "pa__reactions",
          pa.balance AS "pa__balance",
          pa.shot_power AS "pa__shot_power",
          pa.jumping AS "pa__jumping",
          pa.stamina AS "pa__stamina",
          pa.strength AS "pa__strength",
          pa.long_shots AS "pa__long_shots",
          pa.aggression AS "pa__aggression",
          pa.interceptions AS "pa__interceptions",
          pa.positioning AS "pa__positioning",
          pa.vision AS "pa__vision",
          pa.penalties AS "pa__penalties",
          pa.marking AS "pa__marking",
          pa.standing_tackle AS "pa__standing_tackle",
          pa.sliding_tackle AS "pa__sliding_tackle",
          pa.gk_diving AS "pa__gk_diving",
          pa.gk_handling AS "pa__gk_handling",
          pa.gk_kicking AS "pa__gk_kicking",
          pa.gk_positioning AS "pa__gk_positioning",
          pa.gk_reflexes AS "pa__gk_reflexes"
        FROM Player
        INNER JOIN Player_Attributes AS pa
          ON Player.player_api_id = pa.player_api_id
    """)
    db.table('__swan_frame', f1)
    f2 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "Player__weight" < 140
    """)
    f3 = db.sem_filter(f2, on='Player__player_name', into='__swan_ai_1', name='player_name', question='Does this football player prefer his left foot?')
    f4 = db.sem_filter(f3, on='Player__player_name', into='__swan_ai_2', name='player_name', question='Is this football player shorter than 170 cm?')
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          (
            "__swan_ai_1" OR "__swan_ai_2"
          )
    """)
    db.table('__swan_frame', f5)
    f6 = db.sql("""
        SELECT
          COUNT(DISTINCT "Player__player_name" || '|' || CAST("Player__weight" AS TEXT))
        FROM __swan_frame
    """)
    return f6
