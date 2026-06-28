from pathlib import Path

from aiappgraph.io.harmony_layout import parse_layout_file


LAYOUT_XML = """
<root type="Root" bounds="[0,0][1080,2400]">
  <node id="title" type="Text" text="首页" clickable="false" bounds="[0,80][1080,180]" />
  <node id="plus" type="Button" text="+" clickable="true" bounds="[450,2100][630,2350]" />
</root>
""".strip()


def test_parse_layout_file(tmp_path: Path) -> None:
    path = tmp_path / "layout.xml"
    path.write_text(LAYOUT_XML, encoding="utf-8")
    root = parse_layout_file(path, screen_width=1080, screen_height=2400)

    assert root.node_type == "Root"
    assert len(root.children) == 2
    assert root.children[1].clickable is True
    assert round(root.children[1].bounds.top, 3) == 0.875
