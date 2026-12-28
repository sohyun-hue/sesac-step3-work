def enable_foreign_keys(connection):
    connection.execute("PRAGMA foreign_keys = ON")
