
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
    log("Incoming TCP connection")

    try:
        # Read complete HTTP headers
        request = await asyncio.wait_for(
            client_reader.readuntil(b"\r\n\r\n"),
            timeout=15
        )

        # Handle ordinary HTTP health checks
        if b"upgrade: websocket" not in request.lower():
            client_writer.write(
                b"HTTP/1.1 200 OK\r\n"
                b"Content-Length: 2\r\n"
                b"Connection: close\r\n\r\n"
                b"OK"
            )

            await client_writer.drain()
            return

        log("WebSocket request received")

        # Connect to Velocity
        backend_reader, backend_writer = await asyncio.open_connection(
            "127.0.0.1", 25577
        )

        log("Connected to Velocity on port 25577")

        # Forward the WebSocket handshake
        backend_writer.write(request)
        await backend_writer.drain()

        # Forward data in both directions
        await asyncio.gather(
            pipe(
                client_reader,
                backend_writer,
                "client->velocity"
            ),
            pipe(
                backend_reader,
                client_writer,
                "velocity->client"
            )
        )

    except asyncio.IncompleteReadError:
        log("Client disconnected before sending complete headers")

    except asyncio.TimeoutError:
        log("Client header timeout")

    except Exception as e:
        log("connection error:", e)

    finally:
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
