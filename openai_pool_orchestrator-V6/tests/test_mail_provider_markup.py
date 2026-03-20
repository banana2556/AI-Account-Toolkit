from html.parser import HTMLParser
from pathlib import Path


class ProviderItemParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.stack: list[dict[str, str | bool]] = []
        self.nested_provider_items: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = {key: value or "" for key, value in attrs}
        classes = set(attrs_dict.get("class", "").split())
        is_provider_item = tag == "div" and "provider-item" in classes
        provider_name = attrs_dict.get("data-provider", "")

        if is_provider_item:
            parent_provider = next(
                (
                    str(item["provider_name"])
                    for item in reversed(self.stack)
                    if item["is_provider_item"]
                ),
                "",
            )
            if parent_provider:
                self.nested_provider_items.append((parent_provider, provider_name))

        self.stack.append(
            {
                "tag": tag,
                "is_provider_item": is_provider_item,
                "provider_name": provider_name,
            }
        )

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        # Void elements such as <input /> do not affect nesting.
        return None

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index]["tag"] == tag:
                del self.stack[index:]
                break


def test_mail_provider_items_are_not_nested() -> None:
    html = Path("openai_pool_orchestrator/static/index.html").read_text(encoding="utf-8")
    parser = ProviderItemParser()
    parser.feed(html)

    assert parser.nested_provider_items == []
