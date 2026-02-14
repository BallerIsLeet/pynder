import random
import requests
import aiohttp
import asyncio

import aiohttp
from typing import Dict, Any

class ProxyMachine:
    def __init__(self):
        self.proxyempire_key = "rFsmEaMtBZIWH8iWr2NfbHCQT4WQDPktXMZXJvYI"
        self.header = {
            "Authorization": f"Bearer {self.proxyempire_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        self.base_url = "https://panel.proxyempire.io/api"
        self.proxy_username = "WiOoR8SYSNiryNYs"
        self.proxy_base = "rotating.proxyempire.io"
        self.port_range_min = 9000
        self.port_range_max = 9999 
        self.countries = []

    async def send_request(self, endpoint: str, method: str = "GET", data: Dict[str, Any] = None) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        async with aiohttp.ClientSession() as session:
            async with session.request(method, url, headers=self.header, json=data) as response:
                if response.status == 200:
                    return await response.json()
                else:
                    error_message = await response.text()
                    raise Exception(f"Request failed: {response.status} - {error_message}")

    async def _getCountries(self):
        self.countries = await self.send_request("/countries")
        return self.countries

    async def _getCodeForCountry(self, countryName):
        if len(self.countries) <= 0:
            await self._getCountries()
        for country in self.countries:
            if country['name'].lower() == countryName.lower():
                return country['code'].lower()
            
    async def getProxyForCountry(self, countryName):
        code  = await self._getCodeForCountry(countryName) 
        port = random.randint(self.port_range_min, self.port_range_max)
        proxy_string = f"{self.proxy_base}:{str(port)}:{self.proxy_username}:mobile;{code};;;"
        return proxy_string
    
    async def _getUsageInfo(self):
        return await self.send_request("/main-user")
    
async def main():
    pm = ProxyMachine()
    usage_info = await pm._getUsageInfo()
    countries = await pm._getCountries()
    code = await pm._getCodeForCountry("canada")

if __name__ == "__main__":
    asyncio.run(main())