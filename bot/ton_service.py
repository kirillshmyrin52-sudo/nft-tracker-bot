import httpx
from typing import List, Dict, Optional
from loguru import logger
from config import settings


class TonService:
    BASE_URL = "https://tonapi.io/v2"

    def __init__(self):
        self.headers = {}
        if settings.TONAPI_KEY:
            self.headers["Authorization"] = f"Bearer {settings.TONAPI_KEY}"

    async def get_collection_info(self, address: str) -> Optional[Dict]:
        async with httpx.AsyncClient(timeout=30) as client:
            try:
                r = await client.get(
                    f"{self.BASE_URL}/nfts/collections/{address}",
                    headers=self.headers
                )
                if r.status_code == 200:
                    return r.json()
            except Exception as e:
                logger.error(f"TON collection info error: {e}")
        return None

    async def get_holders(self, collection_address: str, limit: int = 100) -> List[Dict]:
        """Получить холдеров коллекции (через items)"""
        holders = {}
        async with httpx.AsyncClient(timeout=60) as client:
            try:
                # Получаем NFT коллекции
                r = await client.get(
                    f"{self.BASE_URL}/nfts/collections/{collection_address}/items",
                    params={"limit": limit},
                    headers=self.headers
                )
                if r.status_code != 200:
                    logger.warning(f"TON items error: {r.status_code} {r.text}")
                    return []

                data = r.json()
                items = data.get("nft_items", [])

                for item in items:
                    owner = item.get("owner", {}).get("address")
                    if not owner:
                        continue
                    # Нормализуем адрес
                    owner = owner.replace("0:", "")
                    if owner in holders:
                        holders[owner] += 1
                    else:
                        holders[owner] = 1

                return [{"wallet": w, "balance": b} for w, b in holders.items()]
            except Exception as e:
                logger.error(f"TON holders error: {e}")
                return []

    async def get_wallet_nfts(self, wallet: str) -> List[Dict]:
        async with httpx.AsyncClient(timeout=30) as client:
            try:
                r = await client.get(
                    f"{self.BASE_URL}/accounts/{wallet}/nfts",
                    params={"limit": 100},
                    headers=self.headers
                )
                if r.status_code == 200:
                    data = r.json()
                    return data.get("nft_items", [])
            except Exception as e:
                logger.error(f"TON wallet nfts error: {e}")
        return []


ton_service = TonService()
