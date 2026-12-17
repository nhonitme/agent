"""Global GDT spacing and detail timeout boundaries, without external traffic."""
import asyncio
import sys
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import local_agent as agent


class RequestPacingTests(unittest.IsolatedAsyncioTestCase):
    async def test_zero_timeout_waits_for_detail_response(self):
        async def read(url, headers):
            await asyncio.sleep(0.03)
            return 200, {"ok": True}
        with patch.object(agent, "_gdt_sem", asyncio.Semaphore(1), create=True), \
                patch.object(agent, "_get_token", new=AsyncMock(return_value="token")), \
                patch.object(agent._gdt_request_pacer, "wait", new=AsyncMock()), \
                patch.object(agent, "DETAIL_REQUEST_TIMEOUT", 0), \
                patch.object(agent, "_read_gdt_json", new=read):
            result = await agent._gdt_get_detail("https://example.invalid/invoices/detail?id=1", "u", "p", agent._DetailRateGate())
        self.assertTrue(result["ok"])

    async def test_concurrent_requests_share_five_second_spacing(self):
        clock = [100.0]
        starts = []
        pacer = agent._GDTRequestPacer()

        async def sleep(delay):
            clock[0] += delay

        async def request():
            await pacer.wait()
            starts.append(clock[0])

        with patch.object(agent.time, "monotonic", side_effect=lambda: clock[0]), \
                patch.object(agent.asyncio, "sleep", new=sleep):
            await asyncio.gather(*(request() for _ in range(4)))
        self.assertEqual(starts, [100.0, 105.0, 110.0, 115.0])

    async def test_elapsed_request_time_counts_towards_interval(self):
        pacer = agent._GDTRequestPacer()
        with patch.object(agent.time, "monotonic", side_effect=[100.0, 115.0, 115.0]), \
                patch.object(agent.asyncio, "sleep", new=AsyncMock()) as sleep:
            await pacer.wait()
            await pacer.wait()
        sleep.assert_not_awaited()

    async def test_pacing_wait_does_not_consume_detail_http_timeout(self):
        async def wait():
            await asyncio.sleep(0.04)

        reader = AsyncMock(return_value=(200, {"ok": True}))
        with patch.object(agent, "_gdt_sem", asyncio.Semaphore(1), create=True), \
                patch.object(agent, "_get_token", new=AsyncMock(return_value="token")), \
                patch.object(agent._gdt_request_pacer, "wait", new=wait), \
                patch.object(agent, "DETAIL_REQUEST_TIMEOUT", 0.01), \
                patch.object(agent, "_read_gdt_json", new=reader):
            result = await agent._gdt_get_detail("https://example.invalid/detail", "u", "p", agent._DetailRateGate())
        self.assertTrue(result["ok"])
        self.assertFalse(agent._gdt_request_reserved.get())
        reader.assert_awaited_once()
