import asyncio

async def pipe(r, w):
    try:
        while data := await r.read(8192):
            w.write(data)
            await w.drain()
    except Exception:
        pass
    finally:
        w.close()

async def handle(cr, cw):
    first = await cr.read(4096)
    if not first:
        cw.close()
        return
    if b"Upgrade: websocket" not in first and b"upgrade: websocket" not in first:
        cw.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK")
        await cw.drain()
        cw.close()
        return
    sr = sw = None
    for port in (8080, 8081, 25565):
        try:
            sr, sw = await asyncio.open_connection("127.0.0.1", port)
            break
        except Exception:
            continue
    if not sw:
        cw.close()
        return
    sw.write(first)
    await sw.drain()
    await asyncio.gather(pipe(cr, sw), pipe(sr, cw))

async def main():
    srv = await asyncio.start_server(handle, "0.0.0.0", 10000)
    async with srv:
        await srv.serve_forever()

asyncio.run(main())
