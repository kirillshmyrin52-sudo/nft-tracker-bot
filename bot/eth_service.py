import httpx
from typing import List, Dict, Optional
from loguru import logger
from config import settings


class EthService:
    def __init__(self):
        self.alchemy_key = settings.ALCHEMY_API_KEY
        self.moralis_key = settings.MORALIS_API_KEY

    async def get_holders_alchemy(self, contract: str, limit: int = 100) -> List[Dict]:
        """Через Alchemy getOwnersForCollection"""
        if not self.alchemy_key:
            return []

        url = f"https://eth-mainnet.g.alchemy.com/nft/v3/{self.alchemy_key}/getOwnersForCollection"
        params = {
            "contractAddress": contract,
            "withTokenBalances": "true",
        }

        async with httpx.AsyncClient(timeout=60) as client:
            try:
                r = await client.get(url, params=params)
                if r.status_code != 200:
                    logger.warning(f"Alchemy error: {r.status_code}")
                    return []

                data = r.json()
                owners = data.get("ownerAddresses", [])
                result = []
                for owner in owners[:limit]:
                    # Alchemy может возвращать просто адреса
                    if isinstance(owner, str):
                        result.append({"wallet": owner, "balance": 1})
                    else:
                        result.append({
                            "wallet": owner.get("ownerAddress", ""),
                            "balance": len(owner.get("tokenBalances", []))
                        })
                return result
            except Exception as e:
                logger.error(f"Alchemy holders error: {e}")
                return []

    async def get_wallet_nfts_alchemy(self, wallet: str) -> List[Dict]:
        if not self.alchemy_key:
            return []

        url = f"https://eth-mainnet.g.alchemy.com/nft/v3/{self.alchemy_key}/getNFTsForOwner"
        params = {"owner": wallet, "withMetadata": "true"}

        async with httpx.AsyncClient(timeout=30) as client:
            try:
                r = await client.get(url, params=params)
                if r.status_code == 200:
                    data = r.json()
                    return data.get("ownedNfts", [])
            except Exception as e:
                logger.error(f"Alchemy wallet nfts error: {e}")
        return []

    async def get_holders(self, contract: str, limit: int = 100) -> List[Dict]:
        return await self.get_holders_alchemy(contract, limit)

    async def get_wallet_nfts(self, wallet: str) -> List[Dict]:
        return await self.get_wallet_nfts_alchemy(wallet)


eth_service = EthService()
