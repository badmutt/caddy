def parse_env(text):
    env = {}
    for line in text.splitlines():
        if not line or line.startswith('#'): continue
        key, value = line.split('=', 1)
        env[key] = value
    return env
