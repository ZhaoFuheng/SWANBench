"""SWAN 2.0 european_football_2-08: the Palimpzest program.

The steps of queries/aisql/european_football_2-08.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          Player.player_name,
          Player.weight,
          pa.date AS record_date,
          pa.crossing
        FROM Player
        INNER JOIN Player_Attributes AS pa
          ON Player.player_api_id = pa.player_api_id
        WHERE
          SUBSTRING(pa.date, 1, 4) = '2016' AND pa.overall_rating >= 75
    """)
    db.table('r', f1)
    f2 = db.sql("""
        SELECT
          r.player_name AS "r__player_name",
          r.weight AS "r__weight",
          r.record_date AS "r__record_date",
          r.crossing AS "r__crossing"
        FROM r
    """)
    f3 = db.sem_classify(f2, on='r__player_name', into='__swan_ai_1', name='player_name', question='Which foot does this football player prefer?', labels=['left', 'right'])
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          CAST(100.0 * SUM(
            CASE
              WHEN "r__crossing" >= 75
              THEN CASE WHEN "__swan_ai_1" = 'left' THEN 1 ELSE 0 END
              ELSE 0
            END
          ) AS REAL) / COUNT(*) AS percentage
        FROM __swan_frame
    """)
    return f4
