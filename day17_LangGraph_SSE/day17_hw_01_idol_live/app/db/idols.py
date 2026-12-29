import json


def list_idols(connection):
    return connection.execute(
        "SELECT idol_number, name, image FROM idols ORDER BY idol_number"
    ).fetchall()


def get_idol(connection, idol_number):
    row = connection.execute(
        "SELECT * FROM idols WHERE idol_number = ?", (idol_number,)
    ).fetchone()
    if row is None:
        return None
    idol = dict(row)
    idol["likes"] = json.loads(idol["likes"])
    return idol
