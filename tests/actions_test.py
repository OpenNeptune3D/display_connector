import asyncio

import pytest

from src.controller.actions import ActionsMixin
from src.controller.printer_commands import PrinterCommandsMixin


class TrackingLoop:
    def __init__(self):
        self._loop = asyncio.get_running_loop()
        self.tasks = []

    def create_task(self, coro):
        task = self._loop.create_task(coro)
        self.tasks.append(task)
        return task


class FakeController(ActionsMixin, PrinterCommandsMixin):
    def __init__(self):
        self._loop = TrackingLoop()
        self.requests = []
        self.went_back = False

    async def _send_moonraker_request(self, method, params):
        script = params["script"]
        self.requests.append(("start", script))
        await asyncio.sleep(0.01)
        self.requests.append(("finish", script))

    async def _go_back(self):
        self.went_back = True


@pytest.mark.asyncio
async def test_save_zprobe_accepts_before_saving_config():
    controller = FakeController()

    controller.execute_action("save_zprobe")
    await asyncio.gather(*controller._loop.tasks)

    assert controller.requests == [
        ("start", "ACCEPT"),
        ("finish", "ACCEPT"),
        ("start", "SAVE_CONFIG"),
        ("finish", "SAVE_CONFIG"),
    ]
    assert controller.went_back is True
