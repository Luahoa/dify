from typing import Any, Generator
from datetime import datetime, timedelta
from core.tools.builtin_tool.tool import BuiltinTool
from core.tools.entities.tool_entities import ToolInvokeMessage

class StockPriceTool(BuiltinTool):
    def _invoke(self, user_id: str, tool_parameters: dict[str, Any], conversation_id: str | None = None, app_id: str | None = None, message_id: str | None = None) -> Generator[ToolInvokeMessage, None, None]:
        symbol = tool_parameters.get('symbol', '').upper()
        if not symbol:
            yield self.create_text_message("Please provide a stock symbol.")
            return

        try:
            from vnstock import Vnstock

            # Using VCI source for quote data
            stock = Vnstock().stock(symbol=symbol, source='VCI')

            # Get data for the last 7 days
            end_date = datetime.now().strftime('%Y-%m-%d')
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')

            df = stock.quote.history(start=start_date, end=end_date)

            if df is None or df.empty:
                yield self.create_text_message(f"No stock data found for symbol: {symbol}")
                return

            # Get the latest record
            latest_data = df.iloc[-1]

            # Construct the response
            # Adjust column names based on vnstock VCI return format
            # Usually: time, open, high, low, close, volume
            close_price = latest_data.get('close', latest_data.get('Close', 'N/A'))
            trading_date = latest_data.get('time', latest_data.get('date', latest_data.get('TradingDate', 'N/A')))
            volume = latest_data.get('volume', latest_data.get('Volume', 'N/A'))

            response = (
                f"Stock: {symbol}\n"
                f"Date: {trading_date}\n"
                f"Close Price: {close_price}\n"
                f"Volume: {volume}"
            )

            yield self.create_text_message(response)

        except ImportError:
            yield self.create_text_message("The 'vnstock' library is not installed.")
        except Exception as e:
            yield self.create_text_message(f"Error fetching stock price: {str(e)}")
