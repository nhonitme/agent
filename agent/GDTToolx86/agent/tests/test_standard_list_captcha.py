"""Regression checks for CAPTCHA on ordinary invoice lists."""
import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_agent as agent


class StandardListCaptchaTests(unittest.IsolatedAsyncioTestCase):
    async def test_each_page_uses_fresh_captcha_and_preserves_filters(self):
        for endpoint, ttxly in (("sold", None), ("purchase", 5), ("purchase", 6)):
            with self.subTest(endpoint=endpoint, ttxly=ttxly):
                reader = AsyncMock(side_effect=[
                    (200, {"datas": [{"shdon": "1"}], "state": "next"}),
                    (200, {"datas": [{"shdon": "2"}], "state": ""}),
                ])
                search = "tdlap=ge=12/11/2026T00:00:00;tdlap=le=11/12/2026T23:59:59"
                if ttxly is not None:
                    search += f";ttxly=={ttxly}"
                with patch.object(agent, "_get_token", new=AsyncMock(return_value="token")), \
                        patch.object(agent, "_get_captcha", new=AsyncMock(side_effect=[("k1", "abc123"), ("k2", "xyz456")])), \
                        patch.object(agent, "_gdt_sem", asyncio.Semaphore(1), create=True), \
                        patch.object(agent, "_read_gdt_json", new=reader):
                    items = await agent._fetch_all_pages(
                        agent.GDT_BASE + f"/query/invoices/{endpoint}",
                        f"?sort=tdlap:desc&size=15&search={search}", "u", "p")
                self.assertEqual(len(items), 2)
                for index, call in enumerate(reader.await_args_list):
                    params = parse_qs(urlsplit(call.args[0]).query)
                    self.assertEqual(params["ckey"], [f"k{index + 1}"])
                    self.assertEqual(params["cvalue"], [["abc123", "xyz456"][index]])
                    self.assertEqual(params["search"], [search])
                    self.assertEqual(params["size"], ["15"])
                self.assertEqual(parse_qs(urlsplit(reader.await_args_list[1].args[0]).query)["state"], ["next"])

    async def test_captcha_401_retries_without_discarding_valid_token(self):
        reader = AsyncMock(side_effect=[
            (401, {"message": "Mã captcha không đúng."}),
            (200, {"datas": [], "state": ""}),
        ])
        with patch.object(agent, "_get_token", new=AsyncMock(return_value="token")) as token, \
                patch.object(agent, "_get_captcha", new=AsyncMock(side_effect=[("k1", "abc123"), ("k2", "xyz456")])), \
                patch.object(agent, "_read_gdt_json", new=reader), \
                patch.object(agent.asyncio, "sleep", new=AsyncMock()):
            result = await agent._gdt_get(agent.GDT_BASE + "/query/invoices/sold?size=15", "u", "p", 3)
        self.assertEqual(result["datas"], [])
        token.assert_awaited_once()
        self.assertEqual(reader.await_count, 2)


if __name__ == "__main__":
    unittest.main()
