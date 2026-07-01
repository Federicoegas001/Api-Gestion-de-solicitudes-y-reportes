import httpx

BASE_URL = "http://127.0.0.1:5000"

def get_cliente(id_cliente: int):
    try:
        r = httpx.get(f"{BASE_URL}/api/clientes/{id_cliente}", timeout=5.0)
        if r.status_code == 200 and r.json().get("success"):
            return r.json()["data"]
    except httpx.RequestError:
        pass
    return None

def get_plan(id_plan: int):
    try:
        r = httpx.get(f"{BASE_URL}/api/planes/{id_plan}", timeout=5.0)
        if r.status_code == 200 and r.json().get("success"):
            return r.json()["data"]
    except httpx.RequestError:
        pass
    return None

def get_clientes():
    try:
        r = httpx.get(f"{BASE_URL}/api/clientes?per_page=100", timeout=5.0)
        if r.status_code == 200 and r.json().get("success"):
            return r.json()["data"]
    except httpx.RequestError:
        pass
    return []

def get_planes():
    try:
        r = httpx.get(f"{BASE_URL}/api/planes", timeout=5.0)
        if r.status_code == 200 and r.json().get("success"):
            return r.json()["data"]
    except httpx.RequestError:
        pass
    return []
