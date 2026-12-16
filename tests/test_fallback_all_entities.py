"""Regression test: HA setups whose default dashboard is auto-generated.

A fresh Home Assistant (or one whose default dashboard was never edited)
answers `lovelace/config` with `config_not_found`, and the listed dashboards
can contain no views at all (e.g. only the built-in strategy-based "map").
hastty should fall back to a single view listing every entity instead of
showing "No Lovelace view found."
"""

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hastty.app import HasttyApp
from hastty.config import AppConfig
from tests import mock_ha_server
from tests.mock_ha_server import run_server


async def main() -> None:
    mock_ha_server.SIMULATE_NO_DEFAULT_DASHBOARD = True
    mock_ha_server.EXTRA_DASHBOARDS = [{"url_path": "map", "title": "Map"}]
    mock_ha_server.EXTRA_DASHBOARD_CONFIGS = {"map": {"strategy": {"type": "map"}}}

    runner = await run_server(8770)
    try:
        cfg = AppConfig(base_url="http://127.0.0.1:8770", token="test-token")
        app = HasttyApp(cfg)
        async with app.run_test() as pilot:
            await pilot.pause()
            await asyncio.sleep(0.3)

            assert len(app.screen_stack) == 1, "app crashed on startup"
            assert len(app.views) == 1, f"expected one fallback view, got {app.views}"
            assert app.views[0].title == "All entities"
            assert app.views[0].entity_ids == sorted(s["entity_id"] for s in mock_ha_server.STATES)
            print("OK: no resolvable dashboard views falls back to a view of all entities")

        print("\nALL TESTS PASSED")
    finally:
        await runner.cleanup()


if __name__ == "__main__":
    asyncio.run(main())
