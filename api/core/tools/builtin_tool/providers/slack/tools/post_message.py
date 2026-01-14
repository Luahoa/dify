from typing import Any, Generator
import httpx
from core.tools.builtin_tool.tool import BuiltinTool
from core.tools.entities.tool_entities import ToolInvokeMessage

class PostMessageTool(BuiltinTool):
    def _invoke(self, user_id: str, tool_parameters: dict[str, Any], conversation_id: str | None = None, app_id: str | None = None, message_id: str | None = None) -> Generator[ToolInvokeMessage, None, None]:
        channel = tool_parameters.get('channel')
        text = tool_parameters.get('text')

        # Credentials are injected into self.runtime.credentials
        bot_token = self.runtime.credentials.get('bot_token')

        if not bot_token:
            yield self.create_text_message("Slack Bot Token is not configured in the provider credentials.")
            return

        url = "https://slack.com/api/chat.postMessage"
        headers = {
            "Authorization": f"Bearer {bot_token}",
            "Content-Type": "application/json"
        }
        data = {
            "channel": channel,
            "text": text
        }

        try:
            # Use httpx to make the request
            response = httpx.post(url, headers=headers, json=data, timeout=10.0)
            response.raise_for_status()

            res_json = response.json()
            if res_json.get('ok'):
                yield self.create_text_message(f"Successfully sent message to channel {channel}.")
            else:
                error = res_json.get('error', 'Unknown error')
                yield self.create_text_message(f"Failed to send message to Slack: {error}")

        except Exception as e:
            yield self.create_text_message(f"Error communicating with Slack API: {str(e)}")
