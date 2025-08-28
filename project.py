import json
import re

def flatten_json(data, parent_key='', sep='.'):
    items = []
    if isinstance(data, dict):
        for k, v in data.items():
            new_key = f"{parent_key}{sep}{k}" if parent_key else k
            items.extend(flatten_json(v, new_key, sep=sep).items())
    elif isinstance(data, list):
        for i, v in enumerate(data):
            new_key = f"{parent_key}[{i}]"
            items.extend(flatten_json(v, new_key, sep=sep).items())
    else:
        items.append((parent_key, data))
    return dict(items)


def unflatten_json(flat_data, sep='.'):

    root = {}
    def tokenize(path):
        pattern = re.compile(fr'([^{re.escape(sep)}\[\]]+)|\[(\d+)\]')
        tokens = []
        for k, idx in pattern.findall(path):
            if k:
                tokens.append(("key", k))
            else:
                tokens.append(("index", int(idx)))
        return tokens

    for flat_key, value in flat_data.items():
        tokens = tokenize(flat_key)
        cur = root

        for i, (kind, val) in enumerate(tokens):
            last = (i == len(tokens) - 1)

            if kind == "key":
                if last:
                    # Final assignment at a dict key
                    cur[val] = value
                else:
                    next_kind, _ = tokens[i + 1]
                    # Decide container type for the next hop
                    if next_kind == "index":
                        # Ensure a list exists at this key
                        if val not in cur or not isinstance(cur[val], list):
                            cur[val] = []
                    else:
                        # Ensure a dict exists at this key
                        if val not in cur or not isinstance(cur[val], dict):
                            cur[val] = {}
                    cur = cur[val]

            else:  # kind == "index"
                idx = val
                # At an index step, we must be inside a list
                if not isinstance(cur, list):
                    raise TypeError(f"Unexpected list index in path '{flat_key}' — "
                                    "ensure keys like 'skills[0]' come after a dict key (e.g., 'skills').")

                # Extend list to the needed index
                while len(cur) <= idx:
                    cur.append(None)

                if last:
                    cur[idx] = value
                else:
                    next_kind, _ = tokens[i + 1]
                    # Ensure proper container at this index based on what's next
                    want_list = (next_kind == "index")
                    if cur[idx] is None or (want_list and not isinstance(cur[idx], list)) or (not want_list and not isinstance(cur[idx], dict)):
                        cur[idx] = [] if want_list else {}
                    cur = cur[idx]

    return root


# Example usage
json_data = {
    "name": "Joy",
    "address": {
        "city": "Pandua",
        "state": "West Bengal"
    },
    "skills": [{"Python":{"a":[5,6]}}, "ML","java"]
}

flattened = flatten_json(json_data)
print(json.dumps(flattened, indent=2))

nested_json = unflatten_json(flattened)
print(json.dumps(nested_json, indent=2))
