
import asyncio

def log(*args):
    print("[proxy]", *args, flush=True)


async def pipe(reader, writer, tag):
    total = 0
    try:
        while True:
            data = await reader.read(8192)
            if not data:
                break

            if total == 0:
                log(tag, "first data:", data[:200])

            total += len(data)
            writer.write(data)
            await writer.drain()

    except Exception as e:
        log(tag, "error:", e)

    finally:
        log(tag, "closed after", total, "bytes")
        try:
            writer.close()
            await writer.wait_closed()
        except Exception:
            pass


async def handle(client_reader, client_writer):
    try:
        # Read the complete HTTP request headers.
        request = await client_reader.readuntil(b"\r\n\r\n")

        if b"upgrade: websocket" not in request.lower():
            client_writer.write(
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Length: 2\r\n"
                b"Connection: close\r\n\r\nOK"
            )
            await client_writer.drain()
            client_writer.close()
            await client_writer.wait_closed()
            return

        log("WebSocket request received")

        # WebSocket traffic goes to EaglerXServer, NOT Velocity.
        backend_reader, backend_writer = await asyncio.open_connection(
            "127.0.0.1", 8080
        )

        log("Connected to EaglerXServer on port 8080")

        backend_writer.write(request)
        await backend_writer.drain()

        await asyncio.gather(
            pipe(client_reader, backend_writer, "client->eagler"),
            pipe(backend_reader, client_writer, "eagler->client")
        )

    except Exception as e:
        log("connection error:", e)
        try:
            client_writer.close()
            await client_writer.wait_closed()
        except Exception:
            pass


async def main():
    server = await asyncio.start_server(
        handle,
        "0.0.0.0",
        10000
    )

    log("Listening on 0.0.0.0:10000")

    async with server:
        await server.serve_forever()


asyncio.run(main())
