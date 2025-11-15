from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Dictionary'dan key bo'yicha value olish"""
    if dictionary and isinstance(dictionary, dict):
        return dictionary.get(key)
    return None

