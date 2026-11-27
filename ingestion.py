"""Ingestion API-Football -> DuckDB (mission 1.2, zone plomberie).

Entre : un id de joueur, une ligue, une saison (+ la clé API dans .env).
Sort  : la table `matchs_joueur` dans foot.duckdb, une ligne par match joué
        ou sur la feuille de match, avec la date du téléchargement.

Chaque réponse de l'API est gardée dans cache_api/ : relancer ne coûte rien.
Pour rafraîchir les données, on vide cache_api/ et on relance.
"""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path

import duckdb
import requests
from dotenv import load_dotenv

URL_BASE = "https://v3.football.api-sports.io"
DOSSIER_CACHE = Path("cache_api")
BASE = "foot.duckdb"

# Premier essai : Haaland, Premier League 24/25 (édition 2025, plan gratuit)
JOUEUR = 1100
LIGUE = 39
SAISON = 2024

STATUTS_TERMINES = {"FT", "AET", "PEN"}  # match fini, prolongation, tirs au but


# --- 1. L'appel, avec cache sur disque ---

def appel(route: str, parametres: dict) -> dict:
    """Renvoie le JSON de l'API. Même route + mêmes paramètres = lu sur disque."""
    cle = json.dumps([route, parametres], sort_keys=True)
    fichier = DOSSIER_CACHE / (hashlib.sha256(cle.encode()).hexdigest()[:16] + ".json")
    if fichier.exists():
        return json.loads(fichier.read_text(encoding="utf-8"))

    reponse = requests.get(
        URL_BASE + route,
        headers={"x-apisports-key": os.environ["API_FOOTBALL_KEY"]},
        params=parametres,
        timeout=10,
    )
    reponse.raise_for_status()
    contenu = reponse.json()
    # Piège : l'API répond 200 même en cas d'erreur (quota, paramètre faux)
    if contenu["errors"]:
        raise RuntimeError(f"API-Football {route} {parametres} : {contenu['errors']}")

    DOSSIER_CACHE.mkdir(exist_ok=True)
    fichier.write_text(json.dumps(contenu, ensure_ascii=False), encoding="utf-8")
    print(f"  appel API : {route} {parametres}")
    return contenu


# --- 2. Les trois étapes ---

def club_du_joueur(joueur: int, ligue: int, saison: int) -> tuple[str, int]:
    """Nom du joueur et id de son club dans cette ligue cette saison."""
    rep = appel("/players", {"id": joueur, "season": saison})["response"]
    if not rep:
        raise ValueError(f"Joueur {joueur} introuvable pour la saison {saison}")
    for stat in rep[0]["statistics"]:
        if stat["league"]["id"] == ligue:
            return rep[0]["player"]["name"], stat["team"]["id"]
    raise ValueError(f"Joueur {joueur} : aucun club en ligue {ligue} en {saison}")


def matchs_du_club(club: int, ligue: int, saison: int) -> list[dict]:
    """Les matchs terminés du club dans cette ligue."""
    rep = appel("/fixtures", {"team": club, "league": ligue, "season": saison})["response"]
    return [m for m in rep if m["fixture"]["status"]["short"] in STATUTS_TERMINES]


def ligne_du_match(match: dict, club: int, joueur: int) -> dict | None:
    """Stats du joueur sur ce match, ou None s'il n'était pas sur la feuille."""
    fid = match["fixture"]["id"]
    rep = appel("/fixtures/players", {"fixture": fid, "team": club})["response"]
    for equipe in rep:
        for p in equipe["players"]:
            if p["player"]["id"] != joueur:
                continue
            s = p["statistics"][0]
            domicile = match["teams"]["home"]["id"] == club
            adversaire = match["teams"]["away" if domicile else "home"]["name"]
            return {
                "match_id": fid,
                "date_match": match["fixture"]["date"][:10],
                "adversaire": adversaire,
                "domicile": domicile,
                "minutes": s["games"]["minutes"] or 0,  # None si resté sur le banc
                "buts": s["goals"]["total"] or 0,
                "passes_d": s["goals"]["assists"] or 0,
                "jaunes": s["cards"]["yellow"] or 0,
                "rouges": s["cards"]["red"] or 0,
            }
    return None


# --- 3. Le chargement dans DuckDB ---

def charger(joueur: int, ligue: int, saison: int) -> int:
    """Télécharge et (re)charge les matchs du joueur. Renvoie le nombre de lignes."""
    nom, club = club_du_joueur(joueur, ligue, saison)
    print(f"{nom} (club {club}), ligue {ligue}, saison {saison}")

    lignes = []
    for match in matchs_du_club(club, ligue, saison):
        ligne = ligne_du_match(match, club, joueur)
        if ligne:
            lignes.append(ligne)

    telecharge_le = datetime.now().isoformat(timespec="seconds")
    con = duckdb.connect(BASE)
    con.execute("""
        CREATE TABLE IF NOT EXISTS matchs_joueur (
            joueur_id INTEGER, nom VARCHAR, ligue INTEGER, saison INTEGER,
            match_id INTEGER, date_match DATE, adversaire VARCHAR, domicile BOOLEAN,
            minutes INTEGER, buts INTEGER, passes_d INTEGER,
            jaunes INTEGER, rouges INTEGER, telecharge_le TIMESTAMP
        )
    """)
    # Relancer remplace les lignes au lieu de les doubler
    con.execute(
        "DELETE FROM matchs_joueur WHERE joueur_id = ? AND ligue = ? AND saison = ?",
        [joueur, ligue, saison],
    )
    con.executemany(
        "INSERT INTO matchs_joueur VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            [joueur, nom, ligue, saison, l["match_id"], l["date_match"], l["adversaire"],
             l["domicile"], l["minutes"], l["buts"], l["passes_d"], l["jaunes"],
             l["rouges"], telecharge_le]
            for l in lignes
        ],
    )
    con.close()
    return len(lignes)


if __name__ == "__main__":
    load_dotenv()
    n = charger(JOUEUR, LIGUE, SAISON)
    print(f"{n} matchs chargés dans {BASE}")

    # Critère de fini : les totaux, à comparer avec le site officiel
    con = duckdb.connect(BASE, read_only=True)
    print(con.sql("""
        SELECT nom, count(*) AS matchs, sum(minutes) AS minutes,
               sum(buts) AS buts, sum(passes_d) AS passes_d
        FROM matchs_joueur
        WHERE joueur_id = ? AND ligue = ? AND saison = ?
        GROUP BY nom
    """, params=[JOUEUR, LIGUE, SAISON]))
