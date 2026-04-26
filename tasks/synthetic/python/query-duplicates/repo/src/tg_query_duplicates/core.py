from urllib.parse import parse_qsl
def parse_query(query):
    if query.startswith('?'): query = query[1:]
    return dict(parse_qsl(query, keep_blank_values=True))
