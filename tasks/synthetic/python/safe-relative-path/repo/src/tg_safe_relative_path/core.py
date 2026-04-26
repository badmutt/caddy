import posixpath
def normalize_relative_path(path):
    return posixpath.normpath(path).replace('\\', '/')
