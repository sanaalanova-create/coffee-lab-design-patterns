from patterns import Snack, SnackCreator, OrderEvents
from repository import ShopRepository
from service import CoffeeService
import pytest


def test_cookie_catalog_and_factory(tmp_path):
    repo = ShopRepository(tmp_path / 'upgrade.db')
    repo.initialize()
    repo.initialize()
    cookies = [p for p in repo.products() if p['kind'] == 'snack']
    assert len(cookies) == 2
    assert sorted(p['price'] for p in cookies) == [600, 700]
    assert isinstance(SnackCreator().prepare('Cookie', 600), Snack)
    service = CoffeeService(repo, OrderEvents())
    assert service.drink(cookies[0], []).price == cookies[0]['price']
    with pytest.raises(ValueError):
        service.drink(cookies[0], ['vanilla'])


def test_cookie_checkout_discount(tmp_path):
    repo = ShopRepository(tmp_path / 'checkout.db')
    repo.initialize()
    service = CoffeeService(repo, OrderEvents())
    cookie = next(p for p in repo.products() if p['kind'] == 'snack')
    oid = service.checkout('Guest', 'discount15', [dict(id=cookie['id'], extras=[], quantity=2)])
    assert service.total(repo.items(oid), 'discount15') == 1020
