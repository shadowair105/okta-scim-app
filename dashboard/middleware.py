import json
from django.utils.deprecation import MiddlewareMixin
from .models import RequestLog

class SCIMLogMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.path.startswith('/scim/v2/'):
            # Read body for logging, then restore it so the view can read it again
            try:
                request._body_cache = request.body.decode('utf-8')
            except Exception:
                request._body_cache = ""

    def process_response(self, request, response):
        if request.path.startswith('/scim/v2/'):
            # Ensure the response is rendered if it's a template response
            if hasattr(response, 'render') and callable(response.render):
                response.render()

            # Attempt to decode request & response bodies
            req_body = getattr(request, '_body_cache', '')
            
            try:
                res_body = response.content.decode('utf-8')
                # Optional: format JSON nicely
                try:
                    res_body = json.dumps(json.loads(res_body), indent=2)
                except Exception:
                    pass
            except Exception:
                res_body = "[Binary or undecodable data]"

            try:
                if req_body:
                    req_body = json.dumps(json.loads(req_body), indent=2)
            except Exception:
                pass
                
            RequestLog.objects.create(
                method=request.method,
                path=request.get_full_path(),
                status_code=response.status_code,
                request_body=req_body,
                response_body=res_body
            )
            
        return response

from django.http import HttpResponse, JsonResponse

class TokenAuthMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path.startswith('/scim/v2/'):
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            token_received = auth_header.replace('Bearer ', '').strip()
            if token_received != 'super-secret-token':
                error_payload = {
                    "schemas": ["urn:ietf:params:scim:api:messages:2.0:Error"],
                    "detail": f"Unauthorized: Invalid Token - received '{auth_header}'",
                    "status": "401"
                }
                return JsonResponse(error_payload, status=401, content_type='application/scim+json')
        return self.get_response(request)

class NoAuthCheckMiddleware:
    def __init__(self, get_response=None):
        self.get_response = get_response

    def __call__(self, request, *args, **kwargs):
        response = None
        if hasattr(self, 'process_request'):
            response = self.process_request(request)
        if not response and self.get_response:
            response = self.get_response(request, *args, **kwargs)
        if hasattr(self, 'process_response'):
            response = self.process_response(request, response)
        return response

    def process_request(self, request):
        return None
