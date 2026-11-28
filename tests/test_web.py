from app import create_app

def test_workflow(tmp_path):
    app=create_app(tmp_path/'web.db'); app.testing=True
    c=app.test_client()
    assert c.get('/').status_code==200
    assert c.post('/cart/add',data={'id':1,'quantity':2}).status_code==302
    assert b'Espresso' in c.get('/cart').data
    r=c.post('/checkout',data={'customer':'Demo','discount':'regular','payment':'kaspi'},follow_redirects=True)
    assert b'Order #1' in r.data
    c.post('/admin/order/1/advance')
    assert b'Preparing' in c.get('/orders/1').data
    assert c.get('/admin').status_code==200

def test_language_and_payment(tmp_path):
    app=create_app(tmp_path/'lang.db'); app.testing=True
    c=app.test_client()
    for lang, label in [('kk','Мәзір'),('ru','Меню'),('en','Menu')]:
        r=c.post('/language',data={'lang':lang,'next':'/'},follow_redirects=True)
        assert label.encode() in r.data
    for method,label in [('kaspi','Kaspi'),('card','Bank card'),('apple_pay','Apple Pay')]:
        c.post('/cart/add',data={'id':1,'quantity':1})
        r=c.post('/checkout',data={'customer':'Demo','discount':'regular','payment':method},follow_redirects=True)
        assert label.encode() in r.data
