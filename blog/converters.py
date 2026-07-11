class UnicodeSlugConverter:
    """Path converter that accepts unicode slugs (e.g. Cyrillic), matching
    what Django's slugify(..., allow_unicode=True) produces."""
    regex = r'[-\w]+'

    def to_python(self, value):
        return value

    def to_url(self, value):
        return str(value)
