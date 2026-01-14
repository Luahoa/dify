from typing import Any, Generator
from core.tools.builtin_tool.tool import BuiltinTool
from core.tools.entities.tool_entities import ToolInvokeMessage

class StockInfoTool(BuiltinTool):
    def _invoke(self, user_id: str, tool_parameters: dict[str, Any], conversation_id: str | None = None, app_id: str | None = None, message_id: str | None = None) -> Generator[ToolInvokeMessage, None, None]:
        symbol = tool_parameters.get('symbol', '').upper()
        if not symbol:
            yield self.create_text_message("Please provide a stock symbol.")
            return

        try:
            from vnstock import Vnstock

            # Use TCBS or VCI. TCBS usually has good profile data.
            stock = Vnstock().stock(symbol=symbol, source='TCBS')

            # Try profile first, fallback to overview
            try:
                df = stock.company.profile()
            except Exception:
                df = stock.company.overview()

            if df is None or df.empty:
                yield self.create_text_message(f"No company information found for symbol: {symbol}")
                return

            # Convert first row to dict
            info = df.iloc[0].to_dict()

            # Format the output
            lines = [f"Company Info for {symbol}:"]
            for key, value in info.items():
                lines.append(f"{key}: {value}")

            result = "\n".join(lines)
            yield self.create_text_message(result)

        except ImportError:
            yield self.create_text_message("The 'vnstock' library is not installed.")
        except Exception as e:
            yield self.create_text_message(f"Error fetching stock info: {str(e)}")
