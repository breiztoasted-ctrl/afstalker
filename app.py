import requests
import streamlit as st

st.set_page_config(page_title="Vérification Roblox", page_icon="✈️")


def api(method, url, **kwargs):
    r = requests.request(method, url, timeout=15, **kwargs)
    r.raise_for_status()
    return r.json()


def trouver_id(saisie):
    if saisie.isdigit():
        return int(saisie)
    data = api("POST", "https://users.roblox.com/v1/usernames/users",
               json={"usernames": [saisie], "excludeBannedUsers": False})["data"]
    return data[0]["id"] if data else None


def noms(ids):
    resultat = []
    for i in range(0, len(ids), 100):
        resultat += api("POST", "https://users.roblox.com/v1/users",
                        json={"userIds": ids[i:i + 100], "excludeBannedUsers": False})["data"]
    return resultat


st.title("Vérification d’un compte Roblox")
saisie = st.text_input("Pseudo ou ID").strip()
filtre = st.text_input("Nom à rechercher dans les groupes", "Air France").strip().lower()

if st.button("Analyser") and saisie:
    try:
        uid = trouver_id(saisie)
        if uid is None:
            st.error("Aucun compte avec ce pseudo. Vérifiez l’orthographe.")
            st.stop()

        u = api("GET", f"https://users.roblox.com/v1/users/{uid}")
        st.header(f"{u['displayName']} (@{u['name']})")
        st.write(f"ID : {uid}, compte créé le {u['created'][:10]}, banni : {'oui' if u['isBanned'] else 'non'}")

        groupes = [
            {"Groupe": g["group"]["name"], "Rang": g["role"]["name"],
             "Niveau": g["role"]["rank"], "ID": g["group"]["id"]}
            for g in api("GET", f"https://groups.roblox.com/v2/users/{uid}/groups/roles")["data"]
        ]
        cibles = [g for g in groupes if filtre and filtre in g["Groupe"].lower()]

        st.subheader("Groupes recherchés")
        if cibles:
            st.dataframe(cibles, hide_index=True)
        else:
            st.info("Aucun groupe ne correspond.")

        st.subheader(f"Tous les groupes ({len(groupes)})")
        st.dataframe(groupes, hide_index=True)

        total = api("GET", f"https://friends.roblox.com/v1/users/{uid}/friends/count")["count"]
        st.subheader(f"Amis ({total})")
        try:
            amis = api("GET", f"https://friends.roblox.com/v1/users/{uid}/friends")["data"]
            ids = [a["id"] for a in amis if a["id"] > 0]
            st.dataframe([{"Pseudo": a["name"], "Nom affiché": a["displayName"], "ID": a["id"]}
                          for a in noms(ids)], hide_index=True)
        except requests.RequestException:
            st.warning("La liste d’amis n’est pas accessible.")
    except requests.RequestException as e:
        st.error(f"Roblox n’a pas répondu correctement. Réessayez dans une minute. ({e})")
