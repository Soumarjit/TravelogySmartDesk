from app.database.database_manager import DatabaseManager


class DatabaseRepairService:

    def rebuild_database(self):

        db = DatabaseManager()

        try:
            db.initialize()

        finally:
            db.close()
