import pandas as pd
import sqlite3
import os

class DBSetup:
    def __init__(self, db_name = 'credit_statement.db'):
        self.db_name = db_name
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()

        cursor.execute("PRAGMA foreign_keys = ON;")

        #Create Table
        