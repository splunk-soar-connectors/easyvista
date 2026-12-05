# Copyright (c) 2026 Splunk Inc.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Shared helpers of the connectors: HTTP with sane errors, action dispatch, vault, input checks. No credential is logged."""

import ipaddress
import json
import re

import phantom.app as phantom
import requests
from phantom.action_result import ActionResult


TIMEOUT = 60


class SoarError(Exception):
    pass


def scrub(text, secrets=()):
    text = str(text)
    for s in secrets:
        if s and len(str(s)) >= 4:
            text = text.replace(str(s), "***")
    return re.sub(r"(?i)(bearer|token|password|secret|apikey|api_key)([\"':= ]+)[^\s\"',&]+", r"\1\2***", text)[:1000]


class Http:
    """requests.Session wrapper; proxies come from the platform environment (HTTP_PROXY / HTTPS_PROXY / NO_PROXY)."""

    def __init__(self, base_url, verify=True, timeout=TIMEOUT, secrets=()):
        self.base = (base_url or "").rstrip("/")
        self.s = requests.Session()
        self.s.verify = bool(verify)
        self.timeout = timeout
        self.secrets = list(secrets)

    def call(self, method, path, expect=(200, 201, 202, 204), raw=False, **kw):
        url = path if path.startswith("http") else self.base + path
        try:
            r = self.s.request(method, url, timeout=self.timeout, **kw)
        except requests.exceptions.RequestException as e:
            raise SoarError("cannot reach {}: {}".format(url.split("?")[0], scrub(type(e).__name__ + ": " + str(e), self.secrets)))
        if r.status_code not in expect:
            detail = r.text[:400] if r.text else ""
            raise SoarError("{} {} returned HTTP {}: {}".format(method, url.split("?")[0], r.status_code, scrub(detail, self.secrets)))
        if raw:
            return r
        if not r.content:
            return {}
        try:
            return r.json()
        except ValueError:
            return r.text


def dispatch(connector, param):
    """Runs _handle_<action identifier>(param, action_result); the handler returns the success message."""
    ar = connector.add_action_result(ActionResult(dict(param)))
    action = connector.get_action_identifier()
    fn = getattr(connector, "_handle_" + action, None)
    if fn is None:
        return ar.set_status(phantom.APP_ERROR, "unsupported action " + action)
    try:
        msg = fn(param, ar)
        return ar.set_status(phantom.APP_SUCCESS, msg or "done")
    except SoarError as e:
        return ar.set_status(phantom.APP_ERROR, str(e))
    except (ValueError, KeyError, TypeError) as e:
        return ar.set_status(phantom.APP_ERROR, "invalid input or response: {}".format(scrub(e, getattr(connector, "secrets", ()))))


def need(param, key):
    v = param.get(key)
    if v in (None, ""):
        raise SoarError(f"parameter '{key}' is required")
    return v.strip() if isinstance(v, str) else v


def int_param(param, key, default, lo=1, hi=10000):
    v = param.get(key, default)
    try:
        v = int(v)
    except (TypeError, ValueError):
        raise SoarError(f"'{key}' must be an integer")
    if not lo <= v <= hi:
        raise SoarError(f"'{key}' must be between {lo} and {hi}")
    return v


def is_ip(v):
    try:
        ipaddress.ip_address(str(v).strip())
        return True
    except ValueError:
        return False


def vault_add(connector, data, name):
    from phantom.vault import Vault

    res = Vault.create_attachment(data, connector.get_container_id(), file_name=name)
    if not res.get("succeeded"):
        raise SoarError("could not add {} to the vault: {}".format(name, res.get("message")))
    return res["vault_id"]


def vault_read(vault_id):
    from phantom import vault

    ok, msg, info = vault.vault_info(vault_id=vault_id)
    if not ok or not info:
        raise SoarError(f"vault item {vault_id} not found")
    with open(info[0]["path"], "rb") as f:
        return info[0]["name"], f.read()


def main(cls):
    """phenv python <connector>.py <input.json> for local runs."""
    import sys

    if len(sys.argv) < 2:
        print("usage: python <connector>.py <test_input.json>")
        return
    with open(sys.argv[1]) as f:
        in_json = json.load(f)
    c = cls()
    c.print_progress_message = True
    print(json.dumps(json.loads(c._handle_action(json.dumps(in_json), None)), indent=2))
