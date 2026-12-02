"""Caça de produto que não é SSD (PS5): sem exigir "ssd"/capacidade e sem acessório."""

from app.aggregators.buscape import parse_search_html as parse_buscape
from app.matching import is_main_product, is_ssd_query, matches_terms
from app.stores.amazon import parse_search_html as parse_amazon

QUERIES = ["playstation 5 slim", "ps5 slim"]


def test_is_ssd_query():
    assert is_ssd_query(["ssd nvme 1tb"])
    assert not is_ssd_query(QUERIES)


def test_accessory_after_console_is_ok_before_is_not():
    assert is_main_product("Console PlayStation 5 Slim 1TB + Controle extra")
    assert is_main_product("Sony PlayStation®5 Slim Digital")
    assert not is_main_product("Controle sem fio DualSense para console PlayStation 5")
    assert not is_main_product("Jogo God of War Ragnarok PS5")
    assert not is_main_product("Console PS5 Slim usado")
    assert not is_main_product("Tampas do console PlayStation®5 Slim - Graphite Gray")
    assert not is_main_product("PlayStation 5 Slim Ultra HD Blu-ray Disc Drive, Black [video game]")
    assert is_main_product("PS5 Slim 1TB com Leitor de Disco")


def test_terms_read_registered_mark_and_glued_number():
    assert matches_terms("Console PlayStation®5 Slim", QUERIES)
    assert matches_terms("Playstation5 Slim Digital", QUERIES)
    assert not matches_terms("Console PlayStation 5 Pro", QUERIES)


def _amazon_html(title: str, price: str) -> str:
    return (
        '<div data-component-type="s-search-result" data-asin="B0TEST">'
        f"<h2>{title}</h2>"
        f'<span class="a-price"><span class="a-offscreen">R$ {price}</span></span></div>'
    )


def test_amazon_keeps_console_without_ssd_or_capacity_in_generic_mode():
    html = _amazon_html("Console PlayStation 5 Slim Digital", "3.799,00")
    assert parse_amazon(html) == []  # modo SSD continua descartando
    [hit] = parse_amazon(html, require_ssd=False)
    assert hit.price == 3799.0 and hit.capacity_gb is None and hit.verified


def _buscape_html(name: str) -> str:
    import json

    state = {"props": {"initialReduxState": {"hits": {"hits": [
        {"name": name, "price": 3999.0, "merchantName": "Loja X", "url": "/p"}]}}}}
    return f'<script id="__NEXT_DATA__" type="application/json">{json.dumps(state)}</script>'


def test_buscape_generic_mode_has_no_capacity():
    html = _buscape_html("Console PlayStation 5 Slim 1TB")
    assert parse_buscape(html) == []
    [hit] = parse_buscape(html, require_ssd=False)
    assert hit.capacity_gb is None
