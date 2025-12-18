from django.conf import settings

class DeleteUnusedCookies:
    """
     As we're using JWT we don't need the session cookie and it is conflicting
     with JWT token behavior
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        response.delete_cookie(
            settings.SESSION_COOKIE_NAME,
            path=settings.SESSION_COOKIE_PATH,
            domain=settings.SESSION_COOKIE_DOMAIN,
        )

        return response