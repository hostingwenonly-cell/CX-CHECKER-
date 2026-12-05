# proxy_checker.py
import aiohttp
import asyncio
import time

async def check_single_proxy(proxy_str, timeout=15):
    proxy_str = proxy_str.strip()
    if not proxy_str:
        return {"proxy": proxy_str, "ok": False, "error": "empty"}

    auth = None
    host = port = None

    if "://" in proxy_str:
        from urllib.parse import urlparse
        try:
            p = urlparse(proxy_str)
            host, port = p.hostname, p.port
            if p.username and p.password: auth = f"{p.username}:{p.password}"
        except:
            return {"proxy": proxy_str, "ok": False, "error": "invalid url"}
    else:
        parts = proxy_str.split(":")
        if len(parts) == 2: host, port = parts
        elif len(parts) == 4: host, port, user, pw = parts; auth = f"{user}:{pw}"
        else: return {"proxy": proxy_str, "ok": False, "error": "format: host:port or host:port:user:pass"}

    try: port = int(port)
    except: return {"proxy": proxy_str, "ok": False, "error": "bad port"}

    proxy_url = f"http://{auth}@{host}:{port}" if auth else f"http://{host}:{port}"
    start = time.time()
    
    try:
        async with aiohttp.ClientSession() as sess:
            async with sess.get("http://httpbin.org/ip", proxy=proxy_url, timeout=aiohttp.ClientTimeout(total=timeout), ssl=False) as r:
                latency = int((time.time() - start) * 1000)
                if r.status == 200:
                    data = await r.json()
                    ip = data.get("origin", "").split(",")[0].strip()
                    return {"proxy": proxy_str, "ok": True, "latency": latency, "ip": ip}
                return {"proxy": proxy_str, "ok": False, "latency": latency, "error": f"http {r.status}"}
    except asyncio.TimeoutError:
        return {"proxy": proxy_str, "ok": False, "error": "timeout", "latency": timeout * 1000}
    except Exception as e:
        return {"proxy": proxy_str, "ok": False, "error": str(e)[:80]}

async def check_proxy_list(proxy_lines, concurrency=10):
    sem = asyncio.Semaphore(concurrency)
    async def _one(p):
        async with sem:
            return await check_single_proxy(p)
    tasks = [asyncio.create_task(_one(p)) for p in proxy_lines if p.strip()]
    if not tasks: return []
    return await asyncio.gather(*tasks)