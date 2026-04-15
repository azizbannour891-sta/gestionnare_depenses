# expense_manager/security.py
"""
Configuration de sécurité pour l'application Django
"""

# Paramètres de sécurité recommandés pour la production
SECURITY_SETTINGS = {
    # Protection CSRF
    'CSRF_COOKIE_SECURE': True,  # En production avec HTTPS
    'CSRF_COOKIE_HTTPONLY': True,
    'CSRF_COOKIE_SAMESITE': 'Strict',
    
    # Protection des sessions
    'SESSION_COOKIE_SECURE': True,  # En production avec HTTPS
    'SESSION_COOKIE_HTTPONLY': True,
    'SESSION_COOKIE_SAMESITE': 'Strict',
    'SESSION_COOKIE_AGE': 3600,  # 1 heure
    
    # Protection contre le clickjacking
    'X_FRAME_OPTIONS': 'DENY',
    
    # Protection XSS
    'SECURE_BROWSER_XSS_FILTER': True,
    'SECURE_CONTENT_TYPE_NOSNIFF': True,
    
    # HTTPS
    'SECURE_SSL_REDIRECT': True,  # En production
    'SECURE_HSTS_SECONDS': 31536000,  # 1 an
    'SECURE_HSTS_INCLUDE_SUBDOMAINS': True,
    'SECURE_HSTS_PRELOAD': True,
}

# Headers de sécurité personnalisés
SECURITY_HEADERS = {
    'Referrer-Policy': 'strict-origin-when-cross-origin',
    'Permissions-Policy': 'geolocation=(), microphone=(), camera=()',
    'Content-Security-Policy': (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
        "font-src 'self' https://cdn.jsdelivr.net; "
        "img-src 'self' data:; "
        "connect-src 'self';"
    ),
}

def apply_security_settings(settings_dict):
    """
    Applique les paramètres de sécurité au dictionnaire de settings Django
    """
    for key, value in SECURITY_SETTINGS.items():
        settings_dict[key] = value
    
    return settings_dict