import json
import logging
from odoo import http,_
from odoo.http import request
import functools
from .common import invalid_response, valid_response
_logger=logging.getLogger(__name__)

def validate_api_key(func):
    @functools.wraps(func)
    def wrap(self, *args, **kwargs):
        headers = request.httprequest.headers
        db = request._cr.dbname
        api_key = headers.get("api_key")
        credentials_include_in_headers = all([db, api_key])

        if not credentials_include_in_headers:
            payload = request.httprequest.data.decode()
            payload = json.loads(payload)
            if not payload or not isinstance(payload, dict) or not payload.get('api_key', False):
                return invalid_response("invalid request", "invalid payload", 422)
            api_key = payload.get('api_key')

        if not api_key or not db:
            return invalid_response("missing error", "either db or api_key is missing", 403)

        user_id = request.env["res.users.apikeys"]._check_credentials(
            scope="rpc", key=api_key
        )
        if not user_id:
            return invalid_response("authentication failed", "authentication failed", 401)

        request.session.uid = user_id
        return func(self, *args, **kwargs)

    return wrap  # <- wrap function itself is returned here



