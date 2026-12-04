from patterns import *
from repository import ShopRepository
from service import CoffeeService
from translations import notification

def setup(tmp_path):
    repo=ShopRepository(tmp_path/'test_database.db'); repo.initialize()
    events=OrderEvents(); events.subscribe(NotificationListener(repo))
    return repo,CoffeeService(repo,events)

def make_order(service, repo, name='Guest'):
    p=repo.products()[0]
    return service.checkout(name,'regular',[dict(id=p['id'],extras=[],quantity=1)])

def test_create_drink(tmp_path):
    repo,_=setup(tmp_path)
    id=repo.save_product('Mocha',1500,'milk')
    drink=repo.product(id)
    assert drink['name']=='Mocha' and drink['price']==1500 and drink['kind']=='milk'

def test_update_drink_price(tmp_path):
    repo,_=setup(tmp_path)
    id=repo.save_product('Mocha',1500,'milk')
    repo.save_product('Mocha',1700,'milk',id)
    assert repo.product(id)['price']==1700

def test_delete_drink(tmp_path):
    repo,_=setup(tmp_path)
    id=repo.save_product('Mocha',1500,'milk')
    repo.delete_product(id)
    assert repo.product(id) is None

def test_orders_by_status(tmp_path):
    repo,service=setup(tmp_path)
    first=make_order(service,repo,'Aru')
    second=make_order(service,repo,'Dana')
    service.advance(second)
    assert [o['id'] for o in repo.orders_by_status('New')]==[first]
    assert [o['id'] for o in repo.orders_by_status('Preparing')]==[second]
    assert repo.orders_by_status('Completed')==[]

def test_notification_on_status_change(tmp_path):
    repo,service=setup(tmp_path)
    id=make_order(service,repo)
    assert len(repo.notifications(id))==1
    service.advance(id)
    notes=repo.notifications(id)
    assert len(notes)==2
    assert notes[0]['message']==f'Order #{id}: Your coffee is being prepared.'

def test_notification_translations(tmp_path):
    repo,service=setup(tmp_path)
    id=make_order(service,repo)
    message=repo.notifications(id)[0]['message']
    assert notification('ru',message)==f'Заказ #{id}: Заказ успешно принят.'
    assert notification('kk',message)==f'Тапсырыс #{id}: Тапсырыс сәтті қабылданды.'
