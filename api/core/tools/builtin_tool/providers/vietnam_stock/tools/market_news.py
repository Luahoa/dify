from typing import Any, Generator
import httpx
from bs4 import BeautifulSoup
from core.tools.builtin_tool.tool import BuiltinTool
from core.tools.entities.tool_entities import ToolInvokeMessage

class MarketNewsTool(BuiltinTool):
    def _invoke(self, user_id: str, tool_parameters: dict[str, Any], conversation_id: str | None = None, app_id: str | None = None, message_id: str | None = None) -> Generator[ToolInvokeMessage, None, None]:
        symbol = tool_parameters.get('symbol', '').upper()

        if symbol:
            yield from self._get_stock_news(symbol)
        else:
            yield from self._get_general_news()

    def _get_stock_news(self, symbol: str) -> Generator[ToolInvokeMessage, None, None]:
        try:
            from vnstock import Vnstock
            # Use TCBS for news
            stock = Vnstock().stock(symbol=symbol, source='TCBS')
            df = stock.company.news()

            if df is None or df.empty:
                 yield self.create_text_message(f"No news found for symbol: {symbol}")
                 return

            # Format news
            news_items = []
            for _, row in df.head(10).iterrows():
                title = row.get('title', 'No Title')
                # TCBS news might not have URL or might be different
                price = row.get('price', '') # impact price?
                time = row.get('publishDate', row.get('time', ''))
                news_items.append(f"- {time}: {title}")

            result = f"News for {symbol}:\n" + "\n".join(news_items)
            yield self.create_text_message(result)

        except ImportError:
            yield self.create_text_message("vnstock library not installed.")
        except Exception as e:
            yield self.create_text_message(f"Error fetching stock news: {str(e)}")

    def _get_general_news(self) -> Generator[ToolInvokeMessage, None, None]:
        url = "https://cafef.vn/trang-chu.rss"
        try:
            response = httpx.get(url, follow_redirects=True, timeout=10.0)
            response.raise_for_status()

            try:
                soup = BeautifulSoup(response.content, 'xml')
            except Exception:
                soup = BeautifulSoup(response.content, 'html.parser')

            items = soup.find_all('item')
            if not items:
                yield self.create_text_message("No news found in CafeF RSS.")
                return

            news_list = []
            for item in items[:10]:
                title = item.title.text if item.title else "No Title"
                link = item.link.text if item.link else "#"
                pub_date = item.pubDate.text if item.pubDate else ""
                news_list.append(f"- {pub_date}: [{title}]({link})")

            result = "General Market News (CafeF):\n" + "\n".join(news_list)
            yield self.create_text_message(result)

        except Exception as e:
            yield self.create_text_message(f"Error fetching CafeF news: {str(e)}")
