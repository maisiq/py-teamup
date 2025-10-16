import aiohttp
import config


class APIError(Exception):
    pass


def add_auth_headers(session):
    session.headers.add("X-Client-ID", config.API_CLIENT_ID)
    session.headers.add("X-Client-Secret", config.API_CLIENT_SECRET)


async def set_task_as_succeeded(task_id):
    async with aiohttp.ClientSession(config.API_BASE_URL) as session:
        add_auth_headers(session)
        async with session.post(f"/api/v1/tasks/{task_id}/") as res:
            if res.status != 200:
                config.log.error("[set_task_as_succeeded] failed to update task's status: %s", await res.json())
                raise APIError("non 200 status code")
            return await res.json()


async def get_user_tasks(user_id):
    async with aiohttp.ClientSession(config.API_BASE_URL) as session:
        add_auth_headers(session)
        async with session.get(f"/api/v1/tasks/user/{user_id}/") as res:
            if res.status != 200:
                config.log.error("[get_user_tasks] failed to get user's tasks: %s", await res.json())
                raise APIError("non 200 status code")
            return await res.json()


async def get_task(task_id):
    async with aiohttp.ClientSession(config.API_BASE_URL) as session:
        add_auth_headers(session)
        async with session.get(f"/api/v1/tasks/{task_id}/") as res:
            if res.status != 200:
                config.log.error("[get_task] failed to get user's task: %s", await res.json())
                raise APIError("non 200 status code")
            return await res.json()
