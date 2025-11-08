from db_manager import SignLanguageDBManager  # <-- adjust import name if different

# # Create the manager (adjust path if needed)
# db = SignLanguageDBManager(db_path="./data/database/sign_learning.db")
#
# # ✅ Print summary of all tables
# db.print_database_info()

import sqlite3
import pandas as pd

db_path = "./data/database/sign_learning.db"

with sqlite3.connect(db_path) as conn:
    # print("📋 Tables:")
    # tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table';", conn)
    # print(tables)
    #
    # print("\n👤 Players table:")
    # print(pd.read_sql_query("SELECT * FROM players LIMIT 5;", conn))
    #
    # print("\n📈 Player progress:")
    # print(pd.read_sql_query("SELECT * FROM player_progress LIMIT 5;", conn))

    print("\n✋ reccomenndations:")
    print(pd.read_sql_query("SELECT * FROM therapy_recommendations LIMIT 50;", conn))
