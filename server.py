import json

from aiohttp import web
from bcrypt import gensalt, hashpw
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from db import Session, Adv, close_orm, init_orm

def hash_password(password: str):
    password = password.encode()
    password = hashpw(password, gensalt())
    password = password.decode()
    return password


app = web.Application()


async def orm_contex(app: web.Application):
    print("SERVER START")
    await init_orm()
    yield
    await close_orm()
    print("SERVER FINISH")


@web.middleware
async def session_middleware(request: web.Request, handler):
    async with Session() as session:
        request.session = session
        response = await handler(request)
        return response


app.cleanup_ctx.append(orm_contex)
app.middlewares.append(session_middleware)


def get_error(err_cls: type[web.HTTPConflict | web.HTTPNotFound], err_msg):
    err_msg = json.dumps({"error": err_msg})
    return err_cls(text=err_msg, content_type="application/json")


class AdvView(web.View):

    @property
    def session(self) -> AsyncSession:
        return self.request.session

    @property
    def adv_id(self) -> int:
        return int(self.request.match_info["adv_id"])

    async def get_adv(self):
        adv_id = int(self.request.match_info["adv_id"])
        adv = await self.session.get(Adv, adv_id)
        if adv is None:
            raise get_error(web.HTTPNotFound, "Advertisement not found")
        return adv

    async def add_adv(self, adv: Adv):
        self.session.add(adv)
        try:
            await self.session.commit()
        except IntegrityError:
            raise get_error(web.HTTPConflict, "Advertisement already exists")

    async def get(self):
        adv = await self.get_adv()
        return web.json_response(adv.dict)

    async def post(self):
        json_data = await self.request.json()
        adv = Adv(
            title=json_data["title"],
            description=json_data["description"],
            owner=json_data["owner"],
            password=hash_password(json_data["password"]),
        )
        await self.add_adv(adv)
        return web.json_response(adv.id_dict)

    async def delete(self):
        adv = await self.get_adv()
        await self.session.delete(adv)
        await self.session.commit()
        return web.json_response({"status": "Deleted"})


app.add_routes(
    [
        web.post("/advs", AdvView),
        web.get(r"/advs/{adv_id:\d+}", AdvView),
        web.delete(r"/advs/{adv_id:\d+}", AdvView),
    ]
)

web.run_app(app)
