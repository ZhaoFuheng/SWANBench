"""SWAN 2.0 european_football_2-17: the Palimpzest program.

The steps of queries/aisql/european_football_2-17.sql in the order it writes them; each db.sem_* call is one
Palimpzest operator over a column of the current rows. Written by `swan-bench translate`.
"""


def run(db):
    f1 = db.sql("""
        SELECT DISTINCT
          Player.player_name,
          Player.weight,
          pa.date AS record_date,
          pa.overall_rating
        FROM Player
        INNER JOIN Player_Attributes AS pa
          ON Player.player_api_id = pa.player_api_id
        WHERE
          SUBSTRING(pa.date, 1, 4) = '2010'
    """)
    db.table('r', f1)
    f2 = db.sql("""
        SELECT
          r.player_name AS "r__player_name",
          r.weight AS "r__weight",
          r.record_date AS "r__record_date",
          r.overall_rating AS "r__overall_rating"
        FROM r
    """)
    f3 = db.sem_map(f2, on='r__player_name', into='__swan_ai_1', name='player_name', question='When was this football player born?', suffix=' Answer with the date only, in YYYY-MM-DD format.')
    db.table('__swan_frame', f3)
    f4 = db.sql("""
        SELECT
          "r__player_name" AS player_name,
          "r__overall_rating" AS overall_rating,
          "__swan_ai_1" AS birthday
        FROM __swan_frame
        ORDER BY
          "r__overall_rating" DESC,
          "r__player_name" NULLS LAST,
          "r__weight" NULLS LAST,
          "r__record_date" NULLS LAST
        LIMIT 5
    """)
    return f4
