import asyncio

def log(*a):
    print("[proxy]", *a, flush=True)

async def pipe(r, w, tag):
    n = 0
    try:
        while data := await r.read(8192):
            if n == 0:
                log(tag, "first chunk:", data[:300])
            n += len(data)
            w.write(data)
            await w.drain()
    except Exception as e:
        log(tag, "error:", e)
    finally:
        log(tag, "ended after", n, "bytes")
        try:
            w.close()
        except Exception:
            pass

async def handle(cr, cw):
    first = await cr.read(4096)
    if not first:
        cw.close()
        return
    is_ws = b"upgrade: websocket" in first.lower()
    if not is_ws:
        cw.write(b"HTTP/1.1 200 OK\r\nContent-Length: 2\r\n\r\nOK")
        await cw.drain()
        cw.close()
        return
    log("request headers:", first[:700])
    sr = sw = None
    for port in (25577, 8080):
        try:
            sr, sw = await asyncio.open_connection("127.0.0.1", port)
            log("connected to backend port", port)
            break
        except Exception as e:
            log("backend port", port, "failed:", e)
    if not sw:
        cw.close()
        return
    sw.write(first)
    await sw.drain()
    await asyncio.gather(pipe(cr, sw, "client->velocity"), pipe(sr, cw, "velocity->client"))

async def main():
    srv = await asyncio.start_server(handle, "0.0.0.0", 10000)
    log("listening on 10000")
    async with srv:
        await srv.serve_forever()

asyncio.run(main())
