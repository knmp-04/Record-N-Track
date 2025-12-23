from django import template

register = template.Library()

@register.filter
def dict_get(dictionary, key):
    """Returns the value for a given key in a dictionary."""
    return dictionary.get(key, "No Limit")
