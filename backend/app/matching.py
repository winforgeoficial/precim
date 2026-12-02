"""Casamento de termos da busca ("ssd nvme 1tb") com o texto de um produto."""

import re

_CAP_TOKEN = re.compile(r"^\d+(?:[.,]\d+)?(?:tb|gb)$")
# termos da busca que o texto pode expressar de outro jeito
_SYNONYMS = {
    "nvme": ("nvme", "m-2", "m.2"),
    "m2": ("m-2", "m.2", "m2"),
    "m.2": ("m-2", "m.2", "m2"),
    "sata": ("sata",),
}


def matches_terms(haystack: str, queries: list[str]) -> bool:
    """True se, para ao menos uma das buscas, todos os termos não numéricos (fora "ssd")
    aparecem no texto. A capacidade é checada à parte (mínimo de GB)."""
    text = normalize_text(haystack)
    for query in queries:
        tokens = [t for t in query.lower().split() if t != "ssd" and not _CAP_TOKEN.match(t)]
        if all(any(alt in text for alt in _SYNONYMS.get(t, (t,))) for t in tokens):
            return True
    return False


def normalize_text(text: str) -> str:
    """Minúsculas, sem ®/™ e com "playstation5"/"playstation®5" lido como "playstation 5"."""
    low = re.sub(r"[®™]", " ", text.lower())
    return re.sub(r"playstation\s*(\d)", r"playstation \1", low)


def is_ssd_query(queries: list[str]) -> bool:
    """Caça de SSD (exige "ssd" e capacidade no anúncio) ou de outro produto (ex.: console)."""
    return any(t == "ssd" for q in queries for t in q.lower().split())


# Anúncio de acessório/jogo/serviço, não do aparelho em si. Só vale para caças que não são de SSD.
_ACCESSORY = re.compile(
    r"\b(?:controle|dualsense|joystick|jogos?|game\s?pass|capa|capinha|case|suporte|base|stand|"
    r"headset|fone|cabo|carregador|cart[aã]o|psn|gift|volante|c[aâ]mera|pulse|ssd|hd externo|"
    r"m[ií]dia|disco|leitor|adesivo|skin|bolsa|mochila|pe[cç]a)\b", re.IGNORECASE)
# Estado do aparelho ou peça avulsa: reprova em qualquer posição do título.
_NOT_NEW = re.compile(
    r"\b(?:usado|seminovo|recondicionado|reparo|conserto|defeito|sucata|vitrine|tampas?|"
    r"faceplates?|disc drive|disk drive|\[video game\])\b", re.IGNORECASE)
_APPLIANCE = re.compile(r"\b(?:console|playstation|ps5)\b", re.IGNORECASE)


def is_main_product(title: str) -> bool:
    """True se o aparelho aparece antes de qualquer palavra de acessório no título.

    "Console PS5 Slim + Controle" passa (aparelho primeiro); "Controle DualSense para
    console PS5" não (acessório primeiro); "Jogo God of War PS5" também não.
    """
    text = normalize_text(title)
    if _NOT_NEW.search(text):
        return False
    bad = _ACCESSORY.search(text)
    if not bad:
        return True
    main = _APPLIANCE.search(text)
    return bool(main and main.start() < bad.start())
