from patterns import *
from repository import ShopRepository
from service import CoffeeService

def setup(tmp_path):
    repo=ShopRepository(tmp_path/'test.db'); repo.initialize()
    events=OrderEvents(); events.subscribe(NotificationListener(repo))
    return repo,CoffeeService(repo,events)

def test_factory():
    assert isinstance(EspressoCreator().prepare('Espresso',800),Espresso)
    assert isinstance(MilkCoffeeCreator().prepare('Latte',1400),MilkCoffee)

def test_decorator():
    d=Extra(Extra(Coffee('Latte',1400),'Vanilla',200),'Oat milk',300)
    assert d.price==1900 and d.name=='Latte + Vanilla + Oat milk'

def test_strategy():
    assert RegularPrice().total(1000)==1000
    assert StudentDiscount().total(1000)==900

def test_state():
    assert New().advance().advance().advance().label=='Completed'
    assert Completed().advance().label=='Completed'

def test_repository(tmp_path):
    repo,_=setup(tmp_path); id=repo.save_product('Test',123,'milk')
    assert repo.product(id)['name']=='Test'
    repo.save_product('Changed',456,'milk',id); assert repo.product(id)['price']==456
    repo.delete_product(id); assert repo.product(id) is None

def test_observer_and_order_crud(tmp_path):
    repo,service=setup(tmp_path); p=repo.products()[0]
    id=service.checkout('Student','student',[dict(id=p['id'],extras=['vanilla'],quantity=2)])
    assert repo.order(id)['status']=='New'
    assert service.total(repo.items(id),'student')==1800
    assert service.advance(id)=='Preparing'
    assert len(repo.notifications(id))==2
    repo.delete_order(id); assert repo.order(id) is None and not repo.notifications(id)

def test_payment_persistence(tmp_path):
    import pytest
    repo, service = setup(tmp_path)
    cart = [dict(id=repo.products()[0]['id'],extras=[],quantity=1)]
    for payment in ('kaspi','card','apple_pay'):
        oid=service.checkout('Demo','regular',cart,payment)
        assert repo.order(oid)['payment']==payment
    with pytest.raises(ValueError): service.checkout('Demo','regular',cart,'invalid')

from patterns import Discount15Strategy

def test_discount_15():
    strategy = Discount15Strategy()
    assert strategy.apply_discount(100) == 85
