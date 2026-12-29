from urllib.parse import quote

from app.db import idols as idol_db


def _image_url(filename):
    return f"/profiles/{quote(filename, safe='')}"


def list_idols(connection):
    return [
        {"idol_number": row["idol_number"], "name": row["name"], "image_url": _image_url(row["image"])}
        for row in idol_db.list_idols(connection)
    ]


def get_idol(connection, idol_number):
    idol = idol_db.get_idol(connection, idol_number)
    if idol is None:
        return None
    idol["image_url"] = _image_url(idol.pop("image"))
    return idol
