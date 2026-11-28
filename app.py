import os, sqlite3
from flask import Flask, render_template, request, session, redirect, url_for, flash, abort
from repository import ShopRepository
from patterns import OrderEvents, NotificationListener
from service import CoffeeService, EXTRAS, DISCOUNTS, PAYMENTS
from translations import translate, description, notification

def create_app(database=None):
    app=Flask(__name__)
    app.secret_key=os.environ.get('SECRET_KEY','local-demo-only')
    repo=ShopRepository(database or os.path.join(app.root_path,'coffee.db'))
    repo.initialize()
    events=OrderEvents(); events.subscribe(NotificationListener(repo))
    service=CoffeeService(repo,events)
    @app.context_processor
    def language_context():
        lang=session.get("lang","en")
        return dict(lang=lang,t=lambda key: translate(lang,key), desc=lambda value: description(lang,value), notice=lambda value: notification(lang,value), payments=PAYMENTS)
    @app.post("/language")
    def language():
        lang=request.form.get("lang")
        if lang not in ("kk","ru","en"): abort(400)
        session["lang"]=lang
        target=request.form.get("next", "/")
        if not target.startswith("/") or target.startswith("//") or "\\" in target: target="/"
        return redirect(target)
    @app.get('/')
    def menu(): return render_template('menu.html',products=repo.products(),extras=EXTRAS)
    @app.post('/cart/add')
    def add():
        id=request.form.get('id',type=int); extras=request.form.getlist('extras'); quantity=request.form.get('quantity',1,type=int)
        if not repo.product(id) or any(e not in EXTRAS for e in extras) or not 1<=quantity<=10: abort(400)
        cart=session.get('cart',[]); cart.append({'id':id,'extras':extras,'quantity':quantity}); session['cart']=cart
        flash('Added to your cart.'); return redirect(url_for('menu'))
    @app.get('/cart')
    def cart():
        rows=[]
        for index,item in enumerate(session.get('cart',[])):
            p=repo.product(item['id'])
            if p:
                drink=service.drink(p,item['extras']); rows.append(dict(index=index,description=drink.name,unit_price=drink.price,quantity=item['quantity']))
        return render_template('cart.html',rows=rows,total=service.total(rows,'regular'),student=service.total(rows,'student'))
    @app.post('/cart/remove/<int:index>')
    def remove(index):
        items=session.get('cart',[])
        if index<len(items): items.pop(index); session['cart']=items
        return redirect(url_for('cart'))
    @app.post('/checkout')
    def checkout():
        try: oid=service.checkout(request.form.get('customer',''),request.form.get('discount','regular'),session.get('cart',[]),request.form.get('payment',''))
        except ValueError as e: flash(str(e)); return redirect(url_for('cart'))
        session['cart']=[]; return redirect(url_for('order',id=oid))
    @app.get('/orders')
    def orders(): return render_template('orders.html',orders=repo.orders())
    @app.get('/orders/<int:id>')
    def order(id):
        o=repo.order(id)
        if not o: abort(404)
        items=repo.items(id)
        return render_template('order.html',order=o,items=items,total=service.total(items,o['discount']),notifications=repo.notifications(id))
    @app.get('/admin')
    def admin(): return render_template('admin.html',products=repo.products(),orders=repo.orders())
    @app.post('/admin/product')
    def save_product():
        name=request.form.get('name','').strip(); price=request.form.get('price',type=int); kind=request.form.get('kind'); id=request.form.get('id',type=int)
        if not name or not price or price<1 or kind not in ('espresso','milk'): abort(400)
        repo.save_product(name,price,kind,id); return redirect(url_for('admin'))
    @app.post('/admin/product/<int:id>/delete')
    def delete_product(id):
        try: repo.delete_product(id)
        except sqlite3.IntegrityError: flash('Cannot delete a drink referenced by an order.')
        return redirect(url_for('admin'))
    @app.post('/admin/order/<int:id>/advance')
    def advance(id):
        try: service.advance(id)
        except ValueError: abort(404)
        return redirect(url_for('admin'))
    @app.post('/admin/order/<int:id>/delete')
    def delete_order(id): repo.delete_order(id); return redirect(url_for('admin'))
    return app

if __name__=='__main__': create_app().run(debug=True)
