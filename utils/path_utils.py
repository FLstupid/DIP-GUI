def shorten_path(path, max_len=48):
    if not path:
        return ""
    try:
        if len(path) <= max_len:
            return path
        tail = path.replace('\\', '/')
        if '/' in tail:
            parts = tail.split('/')
            if len(parts) >= 3:
                return '.../' + '/'.join(parts[-3:])
            return '.../' + parts[-1]
        return '...' + path[-(max_len - 3):]
    except Exception:
        return path
