"""Python 3.8 regression: import on main thread, contention on server thread."""
import asyncio
import json
import sys
import threading
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_agent as agent


class AsyncRuntimeTests(unittest.TestCase):
    def test_token_and_pacer_contention_on_background_server_loop(self):
        pacer = agent._GDTRequestPacer(interval=0.003)
        results, failures = [], []

        async def login(*args):
            await asyncio.sleep(0.01)
            return "offline-token"

        async def work():
            await pacer.wait()
            return await agent._get_token("offline-user", "offline-password")

        async def server():
            results.extend(await asyncio.gather(*(work() for _ in range(8))))

        def thread_main():
            try:
                asyncio.run(server())
            except Exception as exc:
                failures.append(exc)

        with patch.object(agent, "_token_lock", None), \
                patch.object(agent, "_token_cache", {}), \
                patch.object(agent, "_gdt_login", new=AsyncMock(side_effect=login)) as login_mock:
            thread = threading.Thread(target=thread_main, daemon=True)
            thread.start()
            thread.join(timeout=3)
            self.assertFalse(thread.is_alive())
            self.assertEqual(failures, [])
            self.assertEqual(results, ["offline-token"] * 8)
            login_mock.assert_awaited_once()

    def test_debug_redacts_auth_and_captcha_values(self):
        raw = 'https://example?ckey=secret-key&cvalue=secret-value Authorization: Bearer secret-token password=secret-password'
        safe = agent._safe_debug_text(raw)
        for value in ("secret-key", "secret-value", "secret-token", "secret-password"):
            self.assertNotIn(value, safe)
        self.assertIn("ckey=<redacted>&cvalue=<redacted>", safe)


class HttpDebugTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        session = patch.object(agent, "_gdt", MagicMock(), create=True)
        session.start()
        self.addCleanup(session.stop)

    async def test_zero_detail_timeout_disables_http_client_timeout(self):
        response = MagicMock(status_code=200)
        async def chunks():
            yield b'{"ok":true}'
        response.aiter_content = chunks
        stream = MagicMock()
        stream.__aenter__ = AsyncMock(return_value=response)
        stream.__aexit__ = AsyncMock(return_value=False)
        with patch.object(agent._gdt, "stream", return_value=stream) as request, \
                patch.object(agent._gdt_request_pacer, "wait", new=AsyncMock()), \
                patch.object(agent, "DETAIL_REQUEST_TIMEOUT", 0):
            await agent._read_gdt_json("https://example/api/sco-query/invoices/detail?id=1", {})
        self.assertIn("timeout", request.call_args.kwargs)
        self.assertIsNone(request.call_args.kwargs["timeout"])

    async def test_401_logs_response_message_and_redacts_captcha(self):
        response = MagicMock(status_code=401)
        async def chunks():
            yield json.dumps({"message": "Invalid authentication"}).encode()
        response.aiter_content = chunks
        stream = MagicMock()
        stream.__aenter__ = AsyncMock(return_value=response)
        stream.__aexit__ = AsyncMock(return_value=False)
        with patch.object(agent._gdt, "stream", return_value=stream), \
                patch.object(agent._gdt_request_pacer, "wait", new=AsyncMock()), \
                self.assertLogs(agent.log, level="DEBUG") as logs:
            status, data = await agent._read_gdt_json(
                "https://example/api/sco-query/invoices/sold?ckey=hidden-key&cvalue=hidden-value",
                {"request-id": "offline-request"})
        self.assertEqual(status, 401)
        self.assertEqual(data["message"], "Invalid authentication")
        combined = "\n".join(logs.output)
        self.assertIn("HTTP 401", combined)
        self.assertIn("Invalid authentication", combined)
        self.assertNotIn("hidden-key", combined)
        self.assertNotIn("hidden-value", combined)
