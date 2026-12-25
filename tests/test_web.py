from app import create_app

def register(c,name='demo'):
    return c.post('/login?mode=register',data={'username':name,'password':'test-password'})

def admin(c):
    return c.post('/login?mode=admin',data={'username':'admin','password':'coffee-demo-admin'})

def test_workflow(tmp_path,monkeypatch):
    monkeypatch.setenv('ADMIN_PASSWORD','coffee-demo-admin')
    app=create_app(tmp_path/'web.db'); app.testing=True
    c=app.test_client(); assert c.get('/').status_code==200
    assert c.get('/admin').status_code==302
    assert c.post('/admin/order/1/advance').status_code==403
    register(c)
    c.post('/cart/add',data={'id':1,'quantity':2})
    assert b'Espresso' in c.get('/cart').data
    r=c.post('/checkout',data={'customer':'Demo','discount':'regular','payment':'kaspi','branch':1},follow_redirects=True)
    assert b'Order #1' in r.data and b'Abay Ave 100' in r.data
    other=app.test_client(); register(other,'other'); assert other.get('/orders/1').status_code==404
    admin(other); other.post('/admin/order/1/advance')
    assert b'Preparing' in c.get('/orders/1').data
    assert other.get('/admin').status_code==200

def test_language_and_payment(tmp_path):
    app=create_app(tmp_path/'lang.db'); app.testing=True
    c=app.test_client(); register(c)
    for lang,label in [('kk','Мәзір'),('ru','Меню'),('en','Menu')]:
        r=c.post('/language',data={'lang':lang,'next':'/'},follow_redirects=True); assert label.encode() in r.data
    for method,label in [('kaspi','Kaspi'),('card','Bank card'),('apple_pay','Apple Pay')]:
        c.post('/cart/add',data={'id':1,'quantity':1})
        r=c.post('/checkout',data={'customer':'Demo','discount':'regular','payment':method,'branch':2,'demo_card':'test'},follow_redirects=True)
        assert label.encode() in r.data


def test_upgrade_login_cart(tmp_path, monkeypatch):
    monkeypatch.setenv('ADMIN_PASSWORD', 'coffee-demo-admin')
    monkeypatch.setenv('GUEST_PASSWORD', 'coffee-demo-user')
    app = create_app(tmp_path / 'upgrade_web.db'); app.testing = True
    c = app.test_client()
    assert b'Classic cookie' in c.get('/').data
    assert b'cart-badge' in c.get('/').data
    assert b'Beanie' in c.get('/').data
    assert c.post('/cart/add', data={'id':1,'quantity':3}).status_code == 302
    assert b'cart-badge">3' in c.get('/').data
    assert c.post('/cart/quantity/0', data={'quantity':2}).status_code == 302
    assert b'cart-badge">2' in c.get('/').data
    c.post('/login', data={'username':'guest','password':'coffee-demo-user'})
    with c.session_transaction() as s:
        assert s['role']=='user' and s['cart'][0]['quantity']==2
    assert c.post('/admin/order/1/advance').status_code == 403
    c.post('/login', data={'username':'admin','password':'coffee-demo-admin'})
    assert c.get('/admin').status_code == 200
