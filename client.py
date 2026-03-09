import asyncio

from aiohttp import ClientSession


async def main():

    async with ClientSession() as session:

        response = await session.post(
            "http://localhost:8080/advs",
            json={"title": "Adv_1", "description": "Descr_1", "owner": "owner_1", "password": "1234"},
        )
        print(response.status)
        print(await response.text())

        # response = await session.get(
        #     "http://localhost:8080/advs/1",
        # )
        # print(response.status)
        # print(await response.text())

        # response = await session.get(
        #     "http://localhost:8080/advs/2",
        # )
        # print(response.status)
        # print(await response.text())


        # response = await session.delete(
        #     "http://localhost:8080/advs/1",
        # )
        # print(response.status)
        # print(await response.text())


asyncio.run(main())
