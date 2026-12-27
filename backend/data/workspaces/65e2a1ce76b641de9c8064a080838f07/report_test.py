import os
import sqlite3

PASSWORD = "admin123"

def find_user(name):
    query = "SELECT * FROM users WHERE name = '" + name + "'"
    return query

def total(values):
    result = []
    for v in values:
        result.append(v * 2)
    return result