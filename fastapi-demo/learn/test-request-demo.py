import json, urllib.request, urllib.error

def post(payload, content_type="application/json"):
    data = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
    req = urllib.request.Request(
        "http://127.0.0.1:8080/tasks",
        data=data,
        headers={"Content-Type": content_type},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as res:
            body = res.read().decode()
            print(res.status, body)
    except urllib.error.HTTPError as e:
        print(e.code, e.read().decode())

print("--- missing title ---")
post({"description": "x"})
print("--- title null ---")
post({"title": None})
print("--- title number ---")
post({"title": 123, "description": 1})
print("--- empty object ---")
post({})
print("--- empty title ---")
post({"title": ""})
print("--- invalid json ---")
post(b"{", content_type="application/json")
print("--- valid ---")
post({"title": "ok", "description": "d"})