import pytest

try:
    import pandas as pd
except ImportError:
    pd = None
    pytest.skip("Pandas is not available", allow_module_level=True)

from itables import to_html_datatable
from itables.javascript import get_itable_arguments


@pytest.mark.parametrize("allow_html", [True, False])
def test_html_in_table_header(allow_html, df=pd.DataFrame({"<b>B</b>": [1]})):
    html = to_html_datatable(df, allow_html=allow_html)
    print(html)
    assert ("<b>B</b>" in html) == allow_html


@pytest.mark.parametrize(
    "column_filters,section", [("header", "thead"), ("footer", "tfoot")]
)
@pytest.mark.parametrize("allow_html", [True, False])
def test_html_in_table_header_with_column_filters(allow_html, column_filters, section):
    assert pd is not None
    df = pd.DataFrame(
        [[1]],
        columns=pd.MultiIndex.from_tuples([("A & B", "<b>Column</b>")]),
        index=pd.Index([0], name="<i>Index</i>"),
    )
    args = get_itable_arguments(
        df, allow_html=allow_html, column_filters=column_filters, showIndex=True
    )
    assert "table_html" in args
    html = args["table_html"]
    filter_row = html.split(f"<{section}>", 1)[1].split(f"</{section}>", 1)[0]

    if allow_html:
        assert "<th><i>Index</i></th>" in filter_row
        assert "<th>('A & B', '<b>Column</b>')</th>" in filter_row
    else:
        assert "<th>&lt;i&gt;Index&lt;/i&gt;</th>" in filter_row
        assert "<th>('A &amp; B', '&lt;b&gt;Column&lt;/b&gt;')</th>" in filter_row
