import base64
import aiohttp

class MidtransClient:
    def __init__(self, server_key: str, production: bool = False):
        self.server_key = server_key
        self.base_url = "https://app.midtrans.com" if production else "https://app.sandbox.midtrans.com"

    async def create_snap(self, order_id: str, amount: int, customer_id: int) -> dict:
        if not self.server_key:
            raise RuntimeError("MIDTRANS_SERVER_KEY is not configured.")
        credentials = base64.b64encode(f"{self.server_key}:".encode()).decode()
        payload = {
            "transaction_details": {"order_id": order_id, "gross_amount": int(amount)},
            "customer_details": {"first_name": f"Telegram {customer_id}"},
            "expiry": {"unit": "minute", "duration": 30},
        }
        headers = {"Authorization": f"Basic {credentials}", "Content-Type": "application/json"}
        timeout = aiohttp.ClientTimeout(total=20)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(f"{self.base_url}/snap/v1/transactions", json=payload, headers=headers) as response:
                data = await response.json()
                if response.status >= 400:
                    raise RuntimeError(f"Midtrans error ({response.status}): {data}")
                return data
