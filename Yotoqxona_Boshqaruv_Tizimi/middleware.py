"""
Custom middleware for CSRF trusted origins
Ngrok URL'larini avtomatik trusted origins ga qo'shish
"""

from django.conf import settings


class NgrokCSRFMiddleware:
    """
    Ngrok URL'larini avtomatik CSRF trusted origins ga qo'shish
    Faqat DEBUG=True rejimida ishlaydi (development uchun)
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # CSRF middleware'dan oldin trusted origins ni yangilash
        if settings.DEBUG:
            origin = request.META.get('HTTP_ORIGIN', '')
            referer = request.META.get('HTTP_REFERER', '')
            host = request.META.get('HTTP_HOST', '')
            
            # Ngrok URL'ni aniqlash (birinchi origin, keyin referer, keyin host)
            ngrok_origin = None
            if origin and 'ngrok' in origin.lower():
                ngrok_origin = origin
            elif referer and 'ngrok' in referer.lower():
                # Referer'dan ngrok URL'ni ajratib olish
                from urllib.parse import urlparse
                parsed = urlparse(referer)
                ngrok_origin = f"{parsed.scheme}://{parsed.netloc}"
            elif host and 'ngrok' in host.lower():
                # Host'dan ngrok URL'ni yaratish
                scheme = 'https' if request.is_secure() else 'http'
                ngrok_origin = f"{scheme}://{host}"
            
            # Ngrok URL'ni trusted origins ga qo'shish
            if ngrok_origin and ngrok_origin not in settings.CSRF_TRUSTED_ORIGINS:
                settings.CSRF_TRUSTED_ORIGINS.append(ngrok_origin)
                print(f"✅ Ngrok URL trusted origins ga qo'shildi: {ngrok_origin}")
        
        response = self.get_response(request)
        return response

