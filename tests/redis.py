import asyncio
from script.db.manage import RedisManage
from script.exceptions import RedisManageError

KEY = "test:redis:counter"
TEXT_KEY = "test:redis:text"


def check(name:str, condition:bool) -> None:

    print(f"{'PASS' if condition else 'FAIL'} - {name}")

    if not condition:

        raise AssertionError(name)


async def main() -> None:

    instance = await RedisManage.create()

    #Começa limpo
    await instance.delete(KEY)
    await instance.delete(TEXT_KEY)

    #get
    check("get de chave inexistente retorna None", await instance.get(KEY) is None)

    #incr
    check("incr cria a chave com 1", await instance.incr(KEY) == 1)
    check("incr soma de 1 em 1", await instance.incr(KEY) == 2)
    check("incr soma com amount", await instance.incr(KEY, amount=5) == 7)
    check("get retorna o valor", await instance.get(KEY) == "7")

    #ttl
    ttl = await instance.client.ttl(KEY)
    check(f"ttl começa em até 60 (ttl={ttl})", 0 < ttl <= 60)

    await asyncio.sleep(1)
    await instance.incr(KEY)
    check("incr não renova o ttl", await instance.client.ttl(KEY) < ttl)

    #incr em valor que não é número
    await instance.client.set(TEXT_KEY, "abc")

    try:

        await instance.incr(TEXT_KEY)
        check("incr em texto levanta RedisManageError", False)

    except RedisManageError:

        check("incr em texto levanta RedisManageError", True)

    #incr concorrente (passa pelo WatchError e tenta de novo)
    await instance.delete(KEY)
    await asyncio.gather(*[instance.incr(KEY) for _ in range(20)])
    check("20 incr ao mesmo tempo somam 20", await instance.get(KEY) == "20")

    #delete
    check("delete de chave existente retorna True", await instance.delete(KEY) is True)
    check("get depois do delete retorna None", await instance.get(KEY) is None)
    check("delete de chave inexistente retorna False", await instance.delete(KEY) is False)

    #Limpa o que sobrou
    await instance.delete(TEXT_KEY)
    await instance.client.aclose()

    print("Todos os testes passaram")


if __name__ == "__main__":

    asyncio.run(main())
