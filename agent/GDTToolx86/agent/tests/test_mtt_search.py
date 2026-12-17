"""Offline checks for MTT date windows and CAPTCHA requests."""
import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch
from urllib.parse import parse_qs, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_agent as agent


class MttSearchTests(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        session = patch.object(agent, "_gdt", MagicMock(), create=True)
        semaphore = patch.object(agent, "_gdt_sem", asyncio.Semaphore(10), create=True)
        session.start()
        semaphore.start()
        self.addCleanup(session.stop)
        self.addCleanup(semaphore.stop)

    async def test_captcha_skips_invalid_lengths_and_unknown_characters(self):
        response = MagicMock()
        response.json.return_value = {"key": "captcha-key", "content": "svg"}
        with patch.object(agent._gdt, "get", new=AsyncMock(return_value=response)) as get, \
                patch.object(agent._gdt_request_pacer, "wait", new=AsyncMock()) as wait, \
                patch.object(agent, "_solve_svg_captcha", side_effect=["", "abc12", "abc1234", "abc-12", "abc123"]):
            self.assertEqual(await agent._get_captcha(), ("captcha-key", "abc123"))
        self.assertEqual(get.await_count, 5)
        self.assertEqual(wait.await_count, 5)

    async def test_captcha_exhaustion_returns_no_invalid_code(self):
        response = MagicMock()
        response.json.return_value = {"key": "captcha-key", "content": "svg"}
        with patch.object(agent._gdt, "get", new=AsyncMock(return_value=response)) as get, \
                patch.object(agent._gdt_request_pacer, "wait", new=AsyncMock()), \
                patch.object(agent, "_solve_svg_captcha", return_value="abc12"):
            self.assertEqual(await agent._get_captcha(), ("", ""))
        self.assertEqual(get.await_count, 10)

    async def test_invalid_captcha_is_not_sent_to_mtt(self):
        reader = AsyncMock(return_value=(200, {"datas": []}))
        with patch.object(agent, "_get_token", new=AsyncMock(return_value="token")), \
                patch.object(agent, "_get_captcha", new=AsyncMock(side_effect=[("k1", "abc12"), ("k2", "abc123")])), \
                patch.object(agent, "_read_gdt_json", new=reader), \
                patch.object(agent.asyncio, "sleep", new=AsyncMock()):
            await agent._gdt_get(agent.GDT_BASE + "/sco-query/invoices/sold?size=15", "u", "p", 3)
        reader.assert_awaited_once()
        self.assertIn("cvalue=abc123", reader.await_args.args[0])

    async def test_windows_paginate_independently_and_deduplicate(self):
        calls = []
        async def fetch(base, query, *args, **kwargs):
            calls.append(query)
            return [{"khhdon": "C26MAA", "shdon": "1"}]
        with patch.object(agent, "_list_configs", return_value=[("sco-query", "sold", None, "MTT")]), \
                patch.object(agent, "_fetch_all_pages", new=fetch):
            items = await agent._fetch_invoice_list_core(
                "test", "pass", "20261015", "20261025", 1, "fetch-invoice-list")
        self.assertEqual(len(items), 1)
        self.assertEqual(len(calls), 2)
        for query, start, end in zip(calls, (15, 25), (24, 25)):
            self.assertIn(f"tdlap=ge={start}/10/2026T00:00:00;tdlap=le={end}/10/2026T23:59:59", query)
            self.assertNotIn("state=", query)

    async def test_captcha_refreshed_after_rejection(self):
        reader = AsyncMock(side_effect=[
            (400, {"message": "Captcha invalid"}),
            (200, {"datas": [], "state": ""}),
        ])
        with patch.object(agent, "_get_token", new=AsyncMock(return_value="token")), \
                patch.object(agent, "_get_captcha", new=AsyncMock(side_effect=[("k1", "abc123"), ("k2", "xyz456")])), \
                patch.object(agent, "_read_gdt_json", new=reader), \
                patch.object(agent.asyncio, "sleep", new=AsyncMock()):
            await agent._gdt_get(agent.GDT_BASE + "/sco-query/invoices/sold?size=15", "test", "pass", max_attempts=3)
        for call, key, value in zip(reader.await_args_list, ("k1", "k2"), ("abc123", "xyz456")):
            params = parse_qs(urlsplit(call.args[0]).query)
            self.assertEqual(params["ckey"], [key])
            self.assertEqual(params["cvalue"], [value])

    async def test_fetch_all_pages_keeps_prior_when_later_captcha_fails(self):
        page1 = {"khhdon": "C26MAA", "nbmst": "000", "shdon": "1", "khmshdon": "1"}
        source_errors = []
        calls = {"n": 0}

        async def fake_get(url, *args, **kwargs):
            calls["n"] += 1
            if calls["n"] == 1:
                return {"datas": [page1], "state": "next"}
            raise RuntimeError("CAPTCHA tra cứu MTT không hợp lệ")

        with patch.object(agent, "_gdt_get", new=fake_get):
            items = await agent._fetch_all_pages(
                f"{agent.GDT_BASE}/sco-query/invoices/sold",
                "?size=30",
                "u",
                "p",
                phase_label="bán ra - máy tính tiền",
                source_errors=source_errors,
            )
        self.assertEqual(items, [page1])
        self.assertEqual(source_errors, [{"reason_code": "GDT_REQUEST_ERROR", "page": 2}])


if __name__ == "__main__":
    unittest.main()
