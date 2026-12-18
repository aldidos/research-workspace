from src.database.db_conn import mongo_client

db_ghs = mongo_client.ghs

col_repositories = db_ghs.repositories

