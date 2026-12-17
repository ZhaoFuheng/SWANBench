"""SWAN 2.0 european_football_2-25: the Palimpzest program.

The steps of queries/aisql/european_football_2-25.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT
          Team.id AS "Team__id",
          Team.team_api_id AS "Team__team_api_id",
          Team.team_fifa_api_id AS "Team__team_fifa_api_id",
          Team.team_long_name AS "Team__team_long_name",
          ta.id AS "ta__id",
          ta.team_fifa_api_id AS "ta__team_fifa_api_id",
          ta.team_api_id AS "ta__team_api_id",
          ta.date AS "ta__date",
          ta.buildUpPlaySpeed AS "ta__buildUpPlaySpeed",
          ta.buildUpPlaySpeedClass AS "ta__buildUpPlaySpeedClass",
          ta.buildUpPlayDribbling AS "ta__buildUpPlayDribbling",
          ta.buildUpPlayDribblingClass AS "ta__buildUpPlayDribblingClass",
          ta.buildUpPlayPassing AS "ta__buildUpPlayPassing",
          ta.buildUpPlayPassingClass AS "ta__buildUpPlayPassingClass",
          ta.buildUpPlayPositioningClass AS "ta__buildUpPlayPositioningClass",
          ta.chanceCreationPassing AS "ta__chanceCreationPassing",
          ta.chanceCreationPassingClass AS "ta__chanceCreationPassingClass",
          ta.chanceCreationCrossing AS "ta__chanceCreationCrossing",
          ta.chanceCreationCrossingClass AS "ta__chanceCreationCrossingClass",
          ta.chanceCreationShooting AS "ta__chanceCreationShooting",
          ta.chanceCreationShootingClass AS "ta__chanceCreationShootingClass",
          ta.chanceCreationPositioningClass AS "ta__chanceCreationPositioningClass",
          ta.defencePressure AS "ta__defencePressure",
          ta.defencePressureClass AS "ta__defencePressureClass",
          ta.defenceAggression AS "ta__defenceAggression",
          ta.defenceAggressionClass AS "ta__defenceAggressionClass",
          ta.defenceTeamWidth AS "ta__defenceTeamWidth",
          ta.defenceTeamWidthClass AS "ta__defenceTeamWidthClass",
          ta.defenceDefenderLineClass AS "ta__defenceDefenderLineClass"
        FROM Team
        INNER JOIN Team_Attributes AS ta
          ON Team.team_api_id = ta.team_api_id
    """)
    f2 = db.sem_filter(f1, on='Team__team_long_name', into='__swan_ai_1', name='team_long_name', question='Is CLB the three-letter short name of this football team?')
    db.table('__swan_frame', f2)
    f3 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          "__swan_ai_1"
    """)
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          *
        FROM __swan_frame
        WHERE
          SUBSTRING("ta__date", 1, 4) = '2015'
    """)
    db.table('__swan_frame', f4)
    f5 = db.sql("""
        SELECT DISTINCT
          "ta__buildUpPlayPassingClass" AS buildUpPlayPassingClass
        FROM __swan_frame
    """)
    return f5
