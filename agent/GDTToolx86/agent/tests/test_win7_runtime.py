"""Exercise Python 3.8 loop ownership with real local HTTP traffic, offline."""
import asyncio
import contextlib
import json
import sys
import unittest
from unittest.mock import AsyncMock, patch

import local_agent as agent


class Win7RuntimeTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.old_policy = asyncio.get_event_loop_policy()
        if sys.platform == "win32":
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    @classmethod
    def tearDownClass(cls):
        asyncio.set_event_loop_policy(cls.old_policy)

    async def asyncSetUp(self):
        self.started = asyncio.Event()
        site_type = agent.web.TCPSite

        test = self

        class TestSite(site_type):
            async def start(self):
                await super().start()
                test.port = self._server.sockets[0].getsockname()[1]
                test.started.set()

        def make_site(runner, host, port):
            return TestSite(runner, "127.0.0.1", 0)

        self.site_patch = patch.object(agent.web, "TCPSite", side_effect=make_site)
        self.site_patch.start()
        self.addCleanup(self.site_patch.stop)
        self.task = asyncio.create_task(agent._amain())
        try:
            await asyncio.wait_for(self.started.wait(), timeout=5)
        except asyncio.TimeoutError:
            if self.task.done():
                await self.task
            raise

    async def asyncTearDown(self):
        self.task.cancel()
        try:
            with contextlib.suppress(asyncio.CancelledError):
                await self.task
        finally:
            self.site_patch.stop()
            agent._token_cache.clear()

    async def test_health_reports_version_and_architecture_under_pool_contention(self):
        url = "http://127.0.0.1:{}/health".format(self.port)
        responses = await asyncio.gather(*(
            agent._gdt.get(url) for _ in range(agent._gdt.max_clients + 5)
        ))
        for response in responses:
            self.assertEqual(response.status_code, 200)
            data = json.loads(response.content)
            self.assertEqual(data["status"], "ok")
            self.assertEqual(data["version"], agent.APP_VERSION_FALLBACK)
            self.assertEqual(data["architecture"], "x64" if sys.maxsize > 2**32 else "x86")

    async def test_concurrent_token_requests_share_one_login(self):
        async def login(username, password):
            await asyncio.sleep(0.02)
            return "offline-token"

        agent._token_cache.clear()
        with patch.object(agent, "_gdt_login", new=AsyncMock(side_effect=login)) as mock:
            tokens = await asyncio.gather(*(
                agent._get_token("offline-user", "offline-password") for _ in range(5)
            ))
        self.assertEqual(tokens, ["offline-token"] * 5)
        self.assertEqual(mock.await_count, 1)

    async def test_resources_belong_to_server_loop_on_python38(self):
        if sys.version_info[:2] == (3, 8):
            loop = asyncio.get_running_loop()
            self.assertIs(agent._token_lock._loop, loop)
            self.assertIs(agent._gdt.pool._loop, loop)


if __name__ == "__main__":
    unittest.main()
