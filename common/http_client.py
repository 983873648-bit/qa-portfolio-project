"""统一 HTTP 请求封装：Session 复用、超时、鉴权、日志、失败重试。"""
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from common.logger import get_logger
from conf.config import BASE_URL, TIMEOUT

log = get_logger(__name__)


class HttpClient:
    def __init__(self, headers=None, token=None):
        self.session = requests.Session()
        if token:
            self.session.headers.update({"Authorization": f"Bearer {token}"})
        if headers:
            self.session.headers.update(headers)

        # 网络抖动/靶场偶发慢时自动重试：连接失败、429、5xx 共重试 3 次
        retry = Retry(
            total=3,
            backoff_factor=0.5,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"],
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retry)
        self.session.mount("https://", adapter)
        self.session.mount("http://", adapter)

    def request(self, method: str, path: str, **kwargs):
        url = BASE_URL + path if path.startswith("/") else path
        timeout = kwargs.pop("timeout", TIMEOUT + 10)  # 默认 20s，抗网络抖动
        log.info("REQUEST %s %s params=%s json=%s", method, url,
                 kwargs.get("params"), kwargs.get("json"))
        try:
            resp = self.session.request(method, url, timeout=timeout, **kwargs)
        except requests.exceptions.RequestException as exc:
            log.error("REQUEST FAILED %s %s -> %s", method, url, exc)
            raise
        log.info("RESPONSE %s -> status=%s", url, resp.status_code)
        return resp
