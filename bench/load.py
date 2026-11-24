"""Нагрузочный замер: сколько запросов в секунду выдерживают Go-сервис и шлюз.

    python bench/load.py                       # оба сервиса, /ping
    python bench/load.py http://localhost:8091/courses
"""
import argparse
import asyncio
import statistics
import time

import httpx

DEFAULT_URLS = ["http://localhost:8091/ping", "http://localhost:8092/ping"]


async def measure(url: str, requests: int, parallel: int) -> None:
    gate = asyncio.Semaphore(parallel)
    timings: list[float] = []

    async def one(client: httpx.AsyncClient) -> None:
        async with gate:
            t0 = time.perf_counter()
            (await client.get(url)).raise_for_status()
            timings.append((time.perf_counter() - t0) * 1000)

    async with httpx.AsyncClient(limits=httpx.Limits(max_connections=parallel), timeout=10) as client:
        t0 = time.perf_counter()
        await asyncio.gather(*(one(client) for _ in range(requests)))
        wall = time.perf_counter() - t0

    q = statistics.quantiles(timings, n=20)
    print(f"{url}: {requests / wall:.0f} запр/с, медиана {statistics.median(timings):.1f} мс, 95% {q[18]:.1f} мс")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("urls", nargs="*", default=DEFAULT_URLS)
    parser.add_argument("-n", type=int, default=2000, help="число запросов")
    parser.add_argument("-c", type=int, default=50, help="одновременных запросов")
    args = parser.parse_args()
    for url in args.urls:
        asyncio.run(measure(url, args.n, args.c))


if __name__ == "__main__":
    main()
