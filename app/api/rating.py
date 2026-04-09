from fastapi import APIRouter, HTTPException
from app.db.mysql import get_connection
from app.core.elo import calculate_elo

router = APIRouter()

@router.post("/update-rating")
def update_rating(uid_a: str, uid_b: str, result: float):
    if result not in [0, 0.5, 1]:
        raise HTTPException(status_code=400, detail="Invalid result")

    conn = get_connection()
    cursor = conn.cursor()

    # get player A
    cursor.execute("SELECT elo_rating FROM users WHERE uid = %s", (uid_a,))
    row_a = cursor.fetchone()
    if not row_a:
        raise HTTPException(status_code=404, detail="Player A not found")

    # get player B
    cursor.execute("SELECT elo_rating FROM users WHERE uid = %s", (uid_b,))
    row_b = cursor.fetchone()
    if not row_b:
        raise HTTPException(status_code=404, detail="Player B not found")

    r_a = row_a[0]
    r_b = row_b[0]

    # calculate
    new_a, new_b = calculate_elo(r_a, r_b, result)

    # update
    cursor.execute(
        "UPDATE users SET elo_rating = %s WHERE uid = %s",
        (new_a, uid_a)
    )
    cursor.execute(
        "UPDATE users SET elo_rating = %s WHERE uid = %s",
        (new_b, uid_b)
    )

    conn.commit()
    conn.close()

    return {
        "uid_a": uid_a,
        "new_rating_a": new_a,
        "uid_b": uid_b,
        "new_rating_b": new_b
    }