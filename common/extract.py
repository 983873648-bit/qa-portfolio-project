"""轻量 JSON 字段提取器：支持 $..key 与 $.a.b[0].c。"""


def _walk(obj, key):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == key:
                return v
            found = _walk(v, key)
            if found is not None:
                return found
    elif isinstance(obj, list):
        for item in obj:
            found = _walk(item, key)
            if found is not None:
                return found
    return None


def get_by_path(obj, path: str):
    if not path.startswith("$"):
        raise ValueError(f"表达式必须以 $ 开头: {path}")
    if path.startswith("$.."):
        return _walk(obj, path[3:])

    tokens = []
    for part in path[2:].split("."):
        if not part:
            continue
        name = part.split("[")[0]
        if name:
            tokens.append(name)
        for idx in part.replace("]", "").split("["):
            if idx.isdigit():
                tokens.append(int(idx))

    current = obj
    for token in tokens:
        if isinstance(current, dict):
            current = current.get(token)
        elif isinstance(current, list) and isinstance(token, int):
            if token >= len(current):
                return None
            current = current[token]
        else:
            return None
        if current is None:
            return None
    return current
