from workers import WorkerEntrypoint
import asgi


from app.main import app

class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return await asgi.fetch(app=app, req=request, env=self.env)