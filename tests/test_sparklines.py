from datasette.app import Datasette
from datasette_sparklines import render_cell
import pytest


@pytest.mark.asyncio
async def test_plugin_is_installed():
    datasette = Datasette(memory=True)
    response = await datasette.client.get("/-/plugins.json")
    assert response.status_code == 200
    installed_plugins = {p["name"] for p in response.json()}
    assert "datasette-sparklines" in installed_plugins


@pytest.mark.parametrize(
    "value,expected_points",
    (
        ("[1, 3, 2]", "2.0,23.0 100.0,2.0 198.0,12.5"),
        ("[-1.5, 1.5]", "2.0,23.0 198.0,2.0"),
        ("[5, 5]", "2.0,12.5 198.0,12.5"),
        ("[5]", "2.0,12.5 198.0,12.5"),
    ),
)
def test_render_cell_sparkline(value, expected_points):
    svg = render_cell(value)
    assert 'width="200" height="25"' in svg
    assert f'points="{expected_points}"' in svg


@pytest.mark.parametrize(
    "value",
    (
        None,
        5,
        1.5,
        b"[1, 2]",
        "hello",
        "5",
        "{}",
        "[]",
        '[1, "2"]',
        "[true, false]",
        "[1, NaN]",
        "[1, Infinity]",
        "[1, 1" + "0" * 400 + "]",
    ),
)
def test_render_cell_ignores_other_values(value):
    assert render_cell(value) is None


@pytest.mark.asyncio
async def test_svg_is_not_escaped_in_page():
    datasette = Datasette(memory=True)
    response = await datasette.client.get(
        "/_memory",
        params={"sql": "select '[1, 3, 2]' as n, 5 as i, null as z"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert '<svg xmlns="http://www.w3.org/2000/svg" width="200"' in response.text
