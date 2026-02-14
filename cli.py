import asyncio
import base64
import logging
from pathlib import Path
import logging

from tinder import TinderClient
from log import mklog

from ProxyMachine import ProxyMachine

logger = mklog("Tinder", level=logging.DEBUG)

logger.debug("debug")
logger.info("info")
logger.warning("warning")
logger.error("error")
logger.critical("critical")

def mkdirp(directory: str):
    Path(directory).mkdir(parents=True, exist_ok=True)

async def loadProxy():
    #return None
    country="United States"
    pm = ProxyMachine()
    proxy = await pm.getProxyForCountry(countryName=country)
    proxy_host, proxy_port, proxy_user, proxy_password = proxy.split(':')
    return {
        "host": proxy_host,
        "port": int(proxy_port),
        "user": proxy_user,
        "password": proxy_password
    }

async def saveSession(tinder: TinderClient, json_format: bool = False, filename: str = 'session.json'):
    home_dir = Path('./')  # Path.home()
    tinder_dir = home_dir / ".tinder"
    mkdirp(tinder_dir)
    
    session_file = tinder_dir / filename
    with open(session_file, 'w') as f:
        f.write(tinder.toJSON())

    if not json_format:
        logger.info(f'saved to ~/{session_file.relative_to(home_dir)}')

async def loadSession() -> TinderClient:
    proxyOptions = await loadProxy()
    home_dir = Path('./') # Path.home()
    session_file = home_dir / ".tinder" / "session.json"
    
    with open(session_file, 'r') as f:
        tinder = TinderClient.fromJSON(f.read())

    tinder.proxyOptions = proxyOptions
    return tinder

async def initSession():
    proxyOptions = await loadProxy() # rotating.proxyempire.io:9997:WiOoR8SYSNiryNYs:mobile;us;;;
    tinder = TinderClient(proxyOptions=proxyOptions)
    
    logger.info('device details:')
    logger.info(base64.b64decode(tinder.encodedDeviceModel).decode('utf-8'))
    
    logger.info('getting session')
    session_auth = await tinder.healthCheckAuth()
    logger.debug(session_auth)
    logger.info('got JWT!')
    
    logger.info(tinder.persistentDeviceId)
    await saveSession(tinder)

async def main():
    await initSession()

    tinder = await loadSession()
    logger.debug(await tinder.checkIp())
    logger.debug(await tinder.checkIp())
    logger.debug(await tinder.checkIp())
    res = await tinder.authLogin("19701833929")
   
    logger.debug(res)

if __name__ == "__main__":
    asyncio.run(main())