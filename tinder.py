import random
import base64
import uuid
import os
import time
import json
import requests
import aiohttp
import asyncio

from android_fingerprints import fingerprints

# TODO: blackboxprotobuf => protoc instead
import blackboxprotobuf
import blackboxprotobuf.lib.protofile as protofile
from blackboxprotobuf.lib.config import Config
config = Config()
typedef_map = protofile.import_proto(config, input_filename='./proto/api.proto')
config.known_types = typedef_map

def randomDevice() -> str:
    return random.choice(fingerprints)

def generateAppsFlyerId() -> str:
    part1 = str(random.randint(0, int(1e13))).zfill(13)[:13]
    part2 = str(random.randint(0, int(1e16))).zfill(16) + str(random.randint(0, int(1e3))).zfill(3)
    return f"{part1}-{part2[:19]}"

class TinderClient:
    def __init__(self,
                 userAgent: str = None,
                 proxyOptions: dict = None,
                 persistentDeviceId: str = None,
                 appSessionId: str = None,
                 appSessionStartTime: int = None,
                 installId: str = None,
                 encodedDeviceModel: str = None,
                 encodedDeviceCarrier: str = None,
                 mobileCountryCode: int = 310,
                 mobileNetworkCode: int = 240,
                 tinderVersion: str = "13.23.0",
                 storeVariant: str = "Play-Store",
                 osVersion: int = 30,
                 appVersion: str = "4427",
                 platform: str = "android",
                 platformVariant: str = "Google-Play",
                 language: str = "en-US",
                 token: str = None,
                 funnelSessionId: str = None,
                 appsFlyerId: str = None,
                 advertisingId: str = None,
                 refreshToken: str = None,
                 userId: str = None,
                 onboardingToken: str = None,
                 xAuthToken: str = None,
                 userSessionId: str = None,
                 userSessionStartTime: int = None):
        
        self.proxyOptions = proxyOptions or None
        self.refreshToken = refreshToken or None
        self.persistentDeviceId = persistentDeviceId or os.urandom(8).hex()
        self.appSessionId = appSessionId or str(uuid.uuid1())
        self.appSessionStartTime = appSessionStartTime or 0 # null
        self.installId = installId or base64.b64encode(os.urandom(8)).decode('utf-8')
        self.encodedDeviceModel = encodedDeviceModel or base64.b64encode(randomDevice()["device"].encode()).decode('utf-8')
        self.encodedDeviceCarrier = encodedDeviceCarrier or base64.b64encode("wifi".encode()).decode('utf-8')
        self.mobileCountryCode = mobileCountryCode
        self.mobileNetworkCode = mobileNetworkCode
        self.tinderVersion = tinderVersion
        self.storeVariant = storeVariant
        self.language = language
        self.platformVariant = platformVariant
        self.platform = platform
        self.appVersion = appVersion
        self.osVersion = osVersion
        self.userAgent = userAgent or f"Tinder Android Version {self.tinderVersion}"
        self.appsFlyerId = appsFlyerId or generateAppsFlyerId()
        self.advertisingId = advertisingId or str(uuid.uuid1())
        self.funnelSessionId = funnelSessionId or str(uuid.uuid1())
        self.onboardingToken = onboardingToken or None
        self.userId = userId or None
        self.xAuthToken = xAuthToken or None
        self.userSessionId = userSessionId or None
        self.userSessionStartTime = userSessionStartTime or 0 # null
        self.token = token or None

    @staticmethod
    def fromObject(o: dict) -> 'TinderClient':
        return TinderClient(**o)
    
    def toObject(self) -> dict:
        return {
            'userId': self.userId,
            'onboardingToken': self.onboardingToken,
            'refreshToken': self.refreshToken,
            'userAgent': self.userAgent,
            'persistentDeviceId': self.persistentDeviceId,
            'appSessionId': self.appSessionId,
            'appSessionStartTime': self.appSessionStartTime,
            'installId': self.installId,
            'encodedDeviceModel': self.encodedDeviceModel,
            'encodedDeviceCarrier': self.encodedDeviceCarrier,
            'mobileCountryCode': self.mobileCountryCode,
            'mobileNetworkCode': self.mobileNetworkCode,
            'tinderVersion': self.tinderVersion,
            'storeVariant': self.storeVariant,
            'osVersion': self.osVersion,
            'appVersion': self.appVersion,
            'platform': self.platform,
            'appsFlyerId': self.appsFlyerId,
            'advertisingId': self.advertisingId,
            'funnelSessionId': self.funnelSessionId,
            'platformVariant': self.platformVariant,
            'userSessionId': self.userSessionId,
            'token': self.token,
            'language': self.language,
            'xAuthToken': self.xAuthToken,
            'userSessionStartTime': self.userSessionStartTime,
        }

    def toJSON(self) -> str:
        return json.dumps(self.toObject(), indent=2)

    @staticmethod
    def fromJSON(s: str) -> 'TinderClient':
        return TinderClient.fromObject(json.loads(s))

    def getAppSessionTimeElapsed(self) -> float:
        return (time.time() * 1000 - self.appSessionStartTime) / 1000

    def getUserSessionTimeElapsed(self) -> float:
        return (time.time() * 1000 - self.userSessionStartTime) / 1000 if self.userSessionStartTime else None

    async def healthCheckAuth(self) -> dict:
        headers = {
            "user-agent": self.userAgent,
            "os-version": str(self.osVersion),
            "app-version": str(self.appVersion),
            "platform": self.platform,
            "platform-variant": self.platformVariant,
            "x-supported-image-formats": "webp",
            "accept-language": self.language,
            "tinder-version": self.tinderVersion,
            "store-variant": self.storeVariant,
            "persistent-device-id": self.persistentDeviceId,
            "app-session-id": self.appSessionId,
            "app-session-time-elapsed": f"{self.getAppSessionTimeElapsed():.3f}",
            "install-id": self.installId,
            "encoded-device-model": self.encodedDeviceModel,
            "encoded-device-carrier": self.encodedDeviceCarrier,
            "mobile-country-code": str(self.mobileCountryCode),
            "mobile-network-code": str(self.mobileNetworkCode),
            "accept-encoding": "gzip",
        }

        proxies = None
        if self.proxyOptions:
            proxies = {
                # 'http': f"socks5://{self.proxyOptions['host']}:{self.proxyOptions['port']}",
                # 'https': f"socks5://{self.proxyOptions['host']}:{self.proxyOptions['port']}"

                'http': f"http://{self.proxyOptions['user']}:{self.proxyOptions['password']}@{self.proxyOptions['host']}:{self.proxyOptions['port']}",
                #'https': f"https://{self.proxyOptions['user']}:{self.proxyOptions['password']}@{self.proxyOptions['host']}:{self.proxyOptions['port']}"
            }

        response = requests.get("https://api.gotinder.com/healthcheck/auth", headers=headers, proxies=proxies)
        return response.json()
    
    async def checkIp(self):
        async with aiohttp.ClientSession() as session:
            async with session.request(
                method="GET",
                url="https://api64.ipify.org?format=json",
                #proxy=self.proxyOptions,
                #proxy="http://127.0.0.1:8888",
                proxy=f"http://{self.proxyOptions['user']}:{self.proxyOptions['password']}@{self.proxyOptions['host']}:{self.proxyOptions['port']}",
                compress=True
            ) as response:
                return await response.text()

    async def _call(self, url: str, config: dict = {}) -> bytes:
        content_length = len(config.get('body', ''))
        logData = {
            "Proxy Options": self.proxyOptions,
            "Request Payload": True,
            "URL": url if url else None,
            "Token": self.token if self.token else None,
            "Appsflyer-id": self.appsFlyerId if self.appsFlyerId else None,
            "Advertising-id": self.advertisingId if self.advertisingId else None,
            "Funnel-session-id": self.funnelSessionId if self.funnelSessionId else None,
            "User-agent": self.userAgent if self.userAgent else None,
            "Os-version": self.osVersion if self.osVersion else None,
            "App-version": self.appVersion if self.appVersion else None,
            "Platform": self.platform if self.platform else None,
            "Platform-variant": self.platformVariant if self.platformVariant else None,
            "Accept-Language": self.language if self.language else None,
            "x-supported-image-formats": "webp",
            "Persistent-device-id": self.persistentDeviceId if self.persistentDeviceId else None,
            "Tinder-version": self.tinderVersion if self.tinderVersion else None,
            "Store-variant": self.storeVariant if self.storeVariant else None,
            "Install-id": self.installId if self.installId else None,
            "App-session-id": self.appSessionId if self.appSessionId else None,
            "X-Auth-Token": self.xAuthToken if self.xAuthToken else None,
            "App-session-time-elapsed": f"{self.getAppSessionTimeElapsed():.3f}" if self.getAppSessionTimeElapsed() else None,
            "User-session-id": self.userSessionId if self.userSessionId else None,
            "User-session-time-elapsed": f"{self.getUserSessionTimeElapsed():.3f}" if self.getUserSessionTimeElapsed() else None,
            "Content Length": content_length if content_length else None,
            "Content Type": config.get('headers', {}).get('content-type', "application/x-protobuf") if content_length else "application/x-protobuf",
            "Accept-Encoding": "gzip",
        }

        headers = {
            **(config.get('headers', {})),
            'token': self.token,
            'appsflyer-id': self.appsFlyerId,
            'advertising-id': self.advertisingId,
            'funnel-session-id': self.funnelSessionId,
            'user-agent': self.userAgent,
            'os-version': str(self.osVersion),
            'app-version': str(self.appVersion),
            'platform': self.platform,
            'platform-variant': self.platformVariant,
            'x-supported-image-formats': "webp",
            'accept-language': self.language,
            'tinder-version': self.tinderVersion,
            'store-variant': self.storeVariant,
            'x-auth-token': self.xAuthToken,
            'persistent-device-id': self.persistentDeviceId,
            'app-session-id': self.appSessionId,
            'user-session-id': self.userSessionId,
            'user-session-time-elapsed': f"{self.getUserSessionTimeElapsed():.3f}" if self.getUserSessionTimeElapsed() else None,
            'app-session-time-elapsed': f"{self.getAppSessionTimeElapsed():.3f}",
            'install-id': self.installId,
            'content-type': config.get('headers', {}).get('content-type', "application/x-protobuf"),
            #'content-length': str(content_length) if content_length else None, # fix: Chunked Encoding cannot be set
            'accept-encoding': "gzip",
        }

        # HACK: fix Cannot serialize non-str key None
        for k, v in headers.items():
            if v is None:
                headers[k] = 'null'

        try:
            async with aiohttp.ClientSession() as session:
                async with session.request(
                    method=config.get('method', 'POST'),
                    url=url,
                    headers=headers,
                    data=config.get('body', ''),
                    #proxy=self.proxyOptions,
                    #proxy="http://127.0.0.1:8888",
                    proxy=f"http://{self.proxyOptions['user']}:{self.proxyOptions['password']}@{self.proxyOptions['host']}:{self.proxyOptions['port']}",
                    compress=True
                ) as response:
                    return await response.read()
        except Exception as e:
            trace = "An error occurred while making a request to Tinder API"
            error = {
                "trace": trace,
                "error": str(e),
                "request": logData,
            }
            #logger.error(json.dumps(error, indent=2))
            raise Exception(json.dumps(error))

    # TODO: blackboxprotobuf => protoc
    async def authLogin(self, phoneNumber):
        bodyBytes = blackboxprotobuf.encode_message({
            "phone": {
                "phone": phoneNumber
            }
        }, message_type="AuthGatewayRequest", config=config)
        print('AuthGatewayRequest: ' + bodyBytes.hex())

        self.appSessionStartTime = int(time.time() * 1000) # Date.now()
        response = await self._call(
            "https://api.gotinder.com/v3/auth/login", {
                "method": "POST",
                "body": bodyBytes,
            },
        )

        return blackboxprotobuf.decode_message(response, message_type="AuthGatewayResponse", config=config)[0]

    async def verifyOtp(self, phoneNumber, otp):
        bodyBytes = blackboxprotobuf.encode_message({
            "phone_otp": { # phoneOtp => phone_otp
                "phone": {
                    "value": phoneNumber
                }, # StringValue
                "otp": otp
            }
        }, message_type="AuthGatewayRequest", config=config)
        print('AuthGatewayRequest: ' + bodyBytes.hex())

        response = await self._call(
            "https://api.gotinder.com/v3/auth/login", {
                "method": "POST",
                "body": bodyBytes,
            },
        )

        return blackboxprotobuf.decode_message(response, message_type="AuthGatewayResponse", config=config)[0]
    
    async def verifyEmail(self, otp):
        bodyBytes = blackboxprotobuf.encode_message({
            "email_otp": { # emailOtp => email_otp
                "refresh_token": { # refreshToken => refresh_token
                    "value": self.refreshToken,
                },
                "otp": otp
            }
        }, message_type="AuthGatewayRequest", config=config)
        print('AuthGatewayRequest: ' + bodyBytes.hex())

        response = await self._call(
            "https://api.gotinder.com/v3/auth/login", {
                "method": "POST",
                "body": bodyBytes,
            },
        )

        return blackboxprotobuf.decode_message(response, message_type="AuthGatewayResponse", config=config)[0]
    
    # TODO: start-onboarding capture (JSON body)