"""
Accès aux sites SANS navigateur (mode « http », utilisé en ligne) : requêtes HTTP avec l'empreinte
TLS/HTTP2 de Chrome (curl_cffi), cookies conservés par site, pages analysées en Python (parseurs.py).
Mêmes réponses que les scripts exécutés dans les onglets Chrome du mode « navigateur ».
"""
from __future__ import annotations

import asyncio
import json
import re
import time
from typing import Any
from urllib.parse import quote

from curl_cffi.requests import AsyncSession

import parseurs

ENTETES = {"Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
           "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.6"}

DUREE_SESSION = 3600


class TransportHttp:
    def __init__(self, leparking: str = "https://www.leparking.fr"):
        self.leparking = leparking
        self._sessions: dict[str, AsyncSession] = {}
        self._visites: set[str] = set()
        self._ouverte: dict[str, float] = {}      # heure d'ouverture des sessions (cookies)

    def _session(self, source: str) -> AsyncSession:
        s = self._sessions.get(source)
        if s is None:   # une session (cookies) par site, comme un onglet
            s = self._sessions[source] = AsyncSession(impersonate="chrome", timeout=20, headers=ENTETES)
        return s

    async def fermer(self) -> None:
        for s in self._sessions.values():
            try:
                await s.close()
            except Exception:
                pass

    async def _get(self, source: str, url: str, **kw):
        return await self._session(source).get(url, allow_redirects=True, **kw)

    async def appel(self, source: str, genre: str, arg: Any) -> dict:
        try:
            if genre == "leparking":
                return await self._leparking(arg[0])
            url = arg[0] if genre == "liste" else arg
            r = await self._get(source, url)
            h = r.text or ""
            if parseurs.BLOQUE.search(h[:30000]):
                return {"status": 429}
            if genre == "next":
                return {"status": r.status_code, "json": parseurs.next_data(h)}
            if genre == "liste":
                if r.status_code >= 400 and r.status_code != 404:
                    return {"status": r.status_code}
                _, motif, marque = arg
                res = await asyncio.to_thread(parseurs.extraire_liste, h, str(r.url or url), motif, marque)
                return {"status": r.status_code, **res}
            if genre == "fiche":
                if r.status_code >= 400:
                    return {"status": r.status_code}
                return {"status": r.status_code, **await asyncio.to_thread(parseurs.lire_fiche, h, url)}
        except Exception:
            return {"status": 0}
        return {"status": 0}

    async def _oublier(self, source: str) -> None:
        """Ferme la session d'un site : la suivante repartira avec des cookies neufs."""
        s = self._sessions.pop(source, None)
        self._visites.discard(source)
        self._ouverte.pop(source, None)
        if s:
            try:
                await s.close()
            except Exception:
                pass

    async def _leparking(self, ctx: dict) -> dict:
        # le serveur tourne des semaines : une session trop vieille a des cookies expirés
        if time.time() - self._ouverte.get("leparking", time.time()) > DUREE_SESSION:
            await self._oublier("leparking")
        s = self._session("leparking")
        self._ouverte.setdefault("leparking", time.time())
        if "leparking" not in self._visites:   # 1re visite : cookies de session du site
            try:
                await s.get(self.leparking + "/")
            except Exception:
                pass
            self._visites.add("leparking")
        r = await s.post(self.leparking + "/index.php", data="ajax=" + quote(json.dumps(ctx)),
                         headers={"Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                                  "X-Requested-With": "XMLHttpRequest", "Accept": "application/json, text/javascript, */*",
                                  "Referer": self.leparking + "/", "Origin": self.leparking})
        res = {"status": r.status_code} if r.status_code >= 400 else \
            await asyncio.to_thread(parseurs.leparking, r.text, self.leparking)
        if res.get("status", 0) >= 400:            # diagnostic dans les journaux : refus du site ou réponse inattendue ?
            titre = re.search(r"<title>(.{0,80})", r.text or "", re.S)
            print(f"leparking refuse : HTTP {r.status_code}, serveur={r.headers.get('server')}, "
                  f"cf-mitigated={r.headers.get('cf-mitigated')}, taille={len(r.text or '')}, "
                  f"titre={titre.group(1).strip() if titre else None!r}", flush=True)
            await self._oublier("leparking")       # l'essai suivant repart avec une session neuve
        return res
