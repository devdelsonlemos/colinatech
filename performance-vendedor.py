import requests

TOKEN = "pk_81955601_OX4V4CL3XZHMPGWEBGX9PSY1G00IRP1Y"
BASE_URL = "https://api.clickup.com/api/v2"
HEADERS = {"Authorization": TOKEN}


def buscar(caminho):
    r = requests.get(BASE_URL + caminho, headers=HEADERS, timeout=30)
    if r.status_code != 200:
        print(f"      [erro {r.status_code}] em {caminho}: {r.text[:200]}")
        return None
    return r.json()


def mostrar_campos(list_id):
    dados = buscar(f"/list/{list_id}/field")
    if not dados:
        return
    print("       Campos customizados:")
    for c in dados.get("fields", []):
        opcoes = ""
        if c.get("type") == "drop_down":
            nomes = [o["name"] for o in c.get("type_config", {}).get("options", [])]
            if nomes:
                opcoes = f"  [opcoes: {', '.join(nomes)}]"
        print(f"         - {c['name']}  (tipo: {c['type']}, id: {c['id']}){opcoes}")


def explorar():
    print("Explorando seu ClickUp...\n")

    teams = buscar("/team")
    if not teams:
        return

    for team in teams.get("teams", []):
        print(f"WORKSPACE: {team['name']}  (id: {team['id']})")

        spaces = buscar(f"/team/{team['id']}/space?archived=false")
        if not spaces:
            continue

        lista_spaces = spaces.get("spaces", [])
        print(f"  ({len(lista_spaces)} spaces encontrados)")

        for space in lista_spaces:
            print(f"  SPACE: {space['name']}  (id: {space['id']})")

            folders = buscar(f"/space/{space['id']}/folder?archived=false")
            if folders:
                for folder in folders.get("folders", []):
                    print(f"    FOLDER: {folder['name']}")
                    listas_folder = buscar(f"/folder/{folder['id']}/list?archived=false")
                    if listas_folder:
                        for lst in listas_folder.get("lists", []):
                            contagem = lst.get("task_count", "?")
                            print(f"      LIST: {lst['name']}  (id: {lst['id']})  -  {contagem} tarefas")
                            if "crm" in lst["name"].lower():
                                mostrar_campos(lst["id"])

            folderless = buscar(f"/space/{space['id']}/list?archived=false")
            if folderless:
                for lst in folderless.get("lists", []):
                    contagem = lst.get("task_count", "?")
                    print(f"    LIST (sem folder): {lst['name']}  (id: {lst['id']})  -  {contagem} tarefas")
                    if "crm" in lst["name"].lower():
                        mostrar_campos(lst["id"])

        print()


explorar()