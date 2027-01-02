from pathlib import Path
from unittest.mock import patch

import pytest

from itables import to_html_datatable, to_html_static_preview, to_markdown_table

try:
    from itables.sample_pandas_dfs import (
        get_dict_of_test_dfs,
    )
except ImportError:
    pytest.skip("Pandas is not available", allow_module_level=True)


@pytest.fixture(params=["int_float_str", "countries", "int_float_str_categorical"])
def df_name(request):
    return request.param


@pytest.fixture
def df(df_name):
    if df_name == "int_float_str_categorical":
        pd = pytest.importorskip("pandas")

        df = get_dict_of_test_dfs()["int_float_str"].head().copy()
        df["category"] = pd.Categorical(["low", "medium", "high", "medium", "low"])
        return df

    return get_dict_of_test_dfs()[df_name].head()


def test_to_html_datatable(df_name, df):
    ref_html_file = (
        Path(__file__).parent / "data" / "test_to_html_datatable" / f"{df_name}.html"
    )

    # Mock version numbers to make test version-independent
    with (
        patch("itables.javascript.itables_version", "{itables_version}"),
        patch(
            "itables.options.dt_url",
            "https://www.unpkg.com/pydatatables-assets@{pydatatables-assets-version}/dt_bundle.js",
        ),
    ):
        html = to_html_datatable(
            df, table_id="table_id", display_logo_when_loading=False, connected=True
        )

    if not ref_html_file.exists():
        ref_html_file.parent.mkdir(parents=True, exist_ok=True)
        ref_html_file.write_text(html)
        assert (
            False
        ), f"Reference HTML file created at {ref_html_file}. Please verify it and run the test again."

    expected_html = ref_html_file.read_text()
    assert (
        html == expected_html
    ), f"Generated HTML does not match reference for {df_name}."


def test_static_preview_fallback_includes_the_trust_hint(df):
    # Unlike a standalone to_html_static_preview() call (see
    # test_to_html_static_preview.py), the static preview embedded in
    # to_html_datatable() is paired with a hidden interactive table and a
    # swap script, so it's worth hinting at *why* it might stay visible:
    # the notebook isn't trusted yet.
    html = to_html_datatable(df, table_id="table_id", connected=True)
    thead = html.split("<thead>", 1)[1].split("</thead>", 1)[0]
    assert (
        "<noscript>"
        '<span title="JavaScript not allowed. '
        'Please trust this notebook to get interactive tables.">'
        "🔒</span>"
        "</noscript>"
    ) in thead


@pytest.mark.parametrize(
    "length_menu",
    [[{"label": "Five", "value": 5}, 10], [5, 10], [[5, 10], ["Five", "Ten"]]],
)
def test_labeled_page_length_menu_matches_numeric_menu(length_menu):
    df = get_dict_of_test_dfs()["int_float_str"].head(12)
    html = to_html_datatable(df, lengthMenu=length_menu, connected=True)
    assert '"lengthMenu"' in html
    preview = to_html_static_preview(df, lengthMenu=length_menu)
    body = preview.split("<tbody>", 1)[1].split("</tbody>", 1)[0]
    assert body.count("<tr><td") == 5
    assert "7 more rows not shown" in preview
    markdown = to_markdown_table(df, lengthMenu=length_menu)
    assert sum(1 for line in markdown.splitlines() if line.startswith("| ")) - 2 == 5
    assert "7 more rows not shown" in markdown
