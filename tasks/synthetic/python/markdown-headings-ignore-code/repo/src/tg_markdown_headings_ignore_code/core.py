def extract_headings(markdown):
    headings = []
    for line in markdown.splitlines():
        if line.startswith('#'):
            level = len(line) - len(line.lstrip('#'))
            headings.append((level, line[level:].strip()))
    return headings
