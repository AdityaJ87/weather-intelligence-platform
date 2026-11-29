
class WeatherRAGDatabaseRouter:
    """
    Route weather_rag models exclusively to the Neon RAG database.
    Keep all existing Django and weather models on the default database.
    """

    rag_app_label = "weather_rag"
    rag_database = "rag"

    def db_for_read(self, model, **hints):
        if model._meta.app_label == self.rag_app_label:
            return self.rag_database
        return None

    def db_for_write(self, model, **hints):
        if model._meta.app_label == self.rag_app_label:
            return self.rag_database
        return None

    def allow_relation(self, obj1, obj2, **hints):
        app1 = obj1._meta.app_label
        app2 = obj2._meta.app_label

        if self.rag_app_label in (app1, app2):
            return app1 == app2

        return None

    def allow_migrate(self, db, app_label, model_name=None, **hints):
        if db == self.rag_database:
            return app_label == self.rag_app_label

        if app_label == self.rag_app_label:
            return False

        return None
