from supabase_client import supabase

class SupabaseSession:
    def __init__(self, client):
        self.client = client

    def insert(self, table: str, data: dict):
        response = self.client.table(table).insert(data).execute()
        return response

    def select(self, table: str, columns="*", filters=None):
        query = self.client.table(table).select(columns)
        if filters:
            for key, value in filters.items():
                query = query.eq(key, value)
        return query.execute()

    def update(self, table: str, data: dict, filters: dict):
        query = self.client.table(table).update(data)
        for key, value in filters.items():
            query = query.eq(key, value)
        return query.execute()

    def delete(self, table: str, filters: dict):
        query = self.client.table(table).delete()
        for key, value in filters.items():
            query = query.eq(key, value)
        return query.execute()

def get_db():
    session = SupabaseSession(supabase)
    try:
        yield session
    finally:
        pass