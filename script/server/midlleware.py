"Midlleware que confere se o usuario tem permissão de acesso e rate limit"
from fastapi.responses import JSONResponse
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from script.db.manage import RedisManage
from script.config import Settings
class MIdlleware(BaseHTTPMiddleware):

    def __init__(self,app, api_key:str, db:RedisManage, rate_limit:int=100, 
                 global_rate_limit:int=10000, dispatch = None):

        super().__init__(app, dispatch)
        self.db = db 
        self.key = api_key
        self.global_rate = global_rate_limit
        self.rate = rate_limit



    #Confere se o usuario ta permitido
    async def _valid_(self, request:Request) -> JSONResponse|None:

        content = None

        if not "Authorization" in request.headers:

            content =  JSONResponse(
                status_code=401, 
                content={"detail": "Expeted header Authorization"}
            )

        else:

            header = request.headers["Authorization"].replace("Bearer ", "")

            if header != self.key:

                content = JSONResponse(
                    status_code=401, 
                    content={"detail": f"Invalid credential {header}"}
                )

        return content 

    #Confere o rate limit e o global
    async def _limit(self, request:Request) -> JSONResponse|None:

        valid = True

        global_now = await self.db.get(key="global_rate_limit")

        if global_now is not None and int(global_now) > self.global_rate:

            valid = False

        else:

            await self.db.incr(key="global_rate_limit")

            ip = request.client.host 
            name = f"rate_limit:{ip}"
            limit = await self.db.get(key=name)

            if limit is not None and int(limit) >self.rate:
                valid = False
            else:
                await self.db.incr(key=name)

            

        return JSONResponse(
            status_code=429,
            content={"detail": "too many requests"}
        ) if not valid else None 

    async def dispatch(self, request:Request, call_next):

        executions = [self._valid_, self._limit]

        for exc in executions:
            result =await  exc(request)

            if result is not None:
                return result

        return await call_next(request)



    

