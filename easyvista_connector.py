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
"""EasyVista ITSM for Splunk SOAR: tickets through the EasyVista REST API v1 (/api/v1/<account>/requests)."""

import json

import phantom.app as phantom
from phantom.base_connector import BaseConnector

import soarkit as sk


class EasyVistaConnector(BaseConnector):
    def initialize(self):
        c = self.get_config()
        self.secrets = [c.get("api_token"), c.get("password")]
        self.http = sk.Http(
            "{}/api/v1/{}".format(c["base_url"].rstrip("/"), str(c["account"]).strip()), c.get("verify_server_cert", True), secrets=self.secrets
        )
        if c.get("api_token"):
            self.http.s.headers["Authorization"] = "Bearer " + c["api_token"]
        elif c.get("username") and c.get("password"):
            self.http.s.auth = (c["username"], c["password"])
        else:
            return self.set_status(phantom.APP_ERROR, "configure an API token or a user name and password")
        self.http.s.headers["Accept"] = "application/json"
        return phantom.APP_SUCCESS

    def handle_action(self, param):
        return sk.dispatch(self, param)

    @staticmethod
    def _fields(param):
        raw = param.get("fields")
        if not raw:
            return {}
        try:
            obj = json.loads(raw)
        except ValueError:
            raise sk.SoarError("'fields' must be a JSON object")
        if not isinstance(obj, dict):
            raise sk.SoarError("'fields' must be a JSON object")
        return obj

    @staticmethod
    def _rfc(resp):
        href = (resp or {}).get("HREF") or ""
        return href.rstrip("/").split("/")[-1] if href else "", href

    def _handle_test_connectivity(self, param, ar):
        self.save_progress("Querying /requests")
        self.http.call("GET", "/requests", params={"max_rows": 1})
        self.save_progress("Test connectivity passed")
        return "connected"

    def _handle_create_ticket(self, param, ar):
        body = {"catalog_code": sk.need(param, "catalog_code"), "title": sk.need(param, "title")}
        for k in ("description", "requestor_mail", "urgency_id", "severity_id", "external_reference"):
            if param.get(k):
                body[k] = param[k]
        body.update(self._fields(param))
        resp = self.http.call("POST", "/requests", json={"requests": [body]})
        rfc, href = self._rfc(resp)
        ar.add_data({"rfc_number": rfc, "href": href, "response": resp})
        ar.update_summary({"ticket_id": rfc})
        return f"ticket {rfc} created"

    def _handle_get_ticket(self, param, ar):
        rfc = sk.need(param, "rfc_number")
        t = self.http.call("GET", "/requests/" + rfc)
        ar.add_data(t)
        ar.update_summary({"status": ((t.get("STATUS") or {}).get("STATUS_EN")) if isinstance(t, dict) else ""})
        return f"ticket {rfc} retrieved"

    def _handle_update_ticket(self, param, ar):
        rfc = sk.need(param, "rfc_number")
        body = self._fields(param)
        if param.get("comment"):
            body["comment"] = param.get("comment")
        if not body:
            raise sk.SoarError("nothing to update: give a comment or fields")
        self.http.call("PUT", "/requests/" + rfc, json=body)
        ar.add_data({"rfc_number": rfc, "updated": sorted(body)})
        return f"ticket {rfc} updated"

    def _handle_close_ticket(self, param, ar):
        rfc = sk.need(param, "rfc_number")
        closed = {"comment": param.get("comment")} if param.get("comment") else {}
        self.http.call("PUT", "/requests/" + rfc, json={"closed": closed})
        ar.add_data({"rfc_number": rfc, "closed": True})
        return f"ticket {rfc} closed"

    def _handle_list_tickets(self, param, ar):
        q = {"max_rows": sk.int_param(param, "max_rows", 100, 1, 1000)}
        if param.get("search"):
            q["search"] = param.get("search")
        if param.get("fields"):
            q["fields"] = param.get("fields")
        resp = self.http.call("GET", "/requests", params=q)
        rows = resp.get("records") or [] if isinstance(resp, dict) else []
        for r in rows:
            ar.add_data(r)
        ar.update_summary({"total_tickets": len(rows)})
        return f"{len(rows)} ticket(s)"


if __name__ == "__main__":
    sk.main(EasyVistaConnector)
