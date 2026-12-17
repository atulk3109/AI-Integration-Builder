"""Trusted client template shared by the mock test and downloaded integration."""
import logging
import os
import time

logger = logging.getLogger("integration")


class IntegrationClient:
    def __init__(self, plan, token=None, session=None):
        self.plan = plan
        self.token = token or os.getenv("SAAS_API_TOKEN")
        if not self.token:
            raise ValueError("Set SAAS_API_TOKEN.")
        if session is None:
            import requests
            session = requests.Session()
        self.session = session

    def _get(self, path, params):
        auth = self.plan["auth"]
        headers = {"Accept": "application/json"}
        headers[auth["header"]] = ("Bearer " if auth["type"] == "bearer" else "") + self.token
        for attempt in range(3):
            try:
                response = self.session.get(
                    self.plan["base_url"].rstrip("/") + path,
                    headers=headers, params=params, timeout=10,
                    allow_redirects=False
                )
            except Exception:
                logger.warning("API transport failure")
                if attempt == 2:
                    raise RuntimeError("API transport failure") from None
                time.sleep(1)
                continue
            status = response.status_code
            logger.info("GET returned HTTP %s", status)
            if status == 429 or status >= 500:
                if attempt == 2:
                    raise RuntimeError(f"API request failed: HTTP {status}")
                try:
                    delay = min(2, max(0, int(response.headers.get("Retry-After", "1"))))
                except ValueError:
                    delay = 1
                time.sleep(delay)
                continue
            if not 200 <= status < 300:
                raise RuntimeError(f"API request failed: HTTP {status}")
            return response.json()
        raise RuntimeError("Retry limit reached")

    def _collect(self, capability):
        endpoint = self.plan[capability]
        if endpoint is None:
            raise NotImplementedError(f"{capability} not supported by supplied documentation")
        pagination = endpoint["pagination"]
        params = {}
        if pagination["type"] == "page":
            params[pagination["param"]] = pagination["start"]
        items = []
        for _ in range(20):
            data = self._get(endpoint["path"], params)
            if pagination["type"] == "none":
                return data
            if not isinstance(data, dict) or not isinstance(data.get(pagination["items"]), list):
                raise RuntimeError("Unexpected paginated response")
            items.extend(data[pagination["items"]])
            nxt = data.get(pagination["next"])
            if nxt is None or nxt is False or nxt == "":
                return items
            if not isinstance(nxt, (str, int)) or isinstance(nxt, bool):
                raise RuntimeError("Unexpected pagination token")
            if nxt == params.get(pagination["param"]):
                raise RuntimeError("Repeated pagination token")
            params[pagination["param"]] = nxt
        raise RuntimeError("Pagination limit reached")

    def get_users(self):
        return self._collect("users")

    def get_usage(self):
        return self._collect("usage")
