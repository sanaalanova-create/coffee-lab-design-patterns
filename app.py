import os, sqlite3, secrets, hmac
from werkzeug.security import generate_password_hash, check_password_hash
from flask import Flask, render_template, request, session, redirect, url_for, flash, abort
from repository import ShopRepository
from patterns import OrderEvents, NotificationListener
from service import CoffeeService, EXTRAS, DISCOUNTS, PAYMENTS
from translations import translate, description, notification

def create_app(database=None):
    app=Flask(__name__)
    app.secret_key=os.environ.get('SECRET_KEY') or secrets.token_hex(32)
    repo=ShopRepository(database or os.path.join(app.root_path,'coffee.db'))
    repo.initialize()
    events=OrderEvents(); events.subscribe(NotificationListener(repo))
    service=CoffeeService(repo,events)
    @app.before_request
    def protect():
        if request.path.startswith('/admin') and session.get('role') != 'admin':
            return redirect(url_for('login')) if request.method=='GET' else abort(403)
        if request.method=='POST' and not app.testing:
            if not hmac.compare_digest(session.get('csrf',''),request.form.get('csrf','')) or not session.get('csrf'): abort(400)
    @app.context_processor
    def language_context():
        lang=session.get("lang","en")
        if not session.get("csrf"): session["csrf"]=secrets.token_hex(24)
        return dict(cart_count=sum(i['quantity'] for i in session.get('cart',[])),csrf=session["csrf"],branches=repo.branches(),lang=lang,t=lambda key: translate(lang,key), desc=lambda value: description(lang,value), notice=lambda value: notification(lang,value), payments=PAYMENTS)
    @app.post("/language")
    def language():
        lang=request.form.get("lang")
        if lang not in ("kk","ru","en"): abort(400)
        session["lang"]=lang
        target=request.form.get("next", "/")
        if not target.startswith("/") or target.startswith("//") or "\\" in target: target="/"
        return redirect(target)
    @app.route('/login', methods=['GET','POST'])
    def login():
        mode=request.args.get('mode','user')
        if mode not in ('user','admin','register'): abort(404)
        if request.method=='POST':
            name=request.form.get('username','').strip(); password=request.form.get('password','')
            if mode!='register' and name.lower()=='admin':
                valid=name=='admin' and hmac.compare_digest(password,os.environ.get('ADMIN_PASSWORD','coffee-demo-admin'))
                if valid:
                    lang=session.get('lang','en'); session.clear(); session.update(role='admin',lang=lang); return redirect(url_for('admin'))
            elif mode=='register':
                if 3<=len(name)<=60 and 8<=len(password)<=128 and name.lower() not in ('admin','guest'):
                    try:
                        aid=repo.register(name,generate_password_hash(password))
                        cart=session.get('cart',[]); lang=session.get('lang','en'); session.clear(); session.update(role='user',account_id=aid,username=name,cart=cart,lang=lang); return redirect(url_for('menu'))
                    except sqlite3.IntegrityError: pass
            else:
                account=repo.account(name)
                if name=='guest' and not account and hmac.compare_digest(password,os.environ.get('GUEST_PASSWORD','coffee-demo-user')):
                    repo.register(name,generate_password_hash(password)); account=repo.account(name)
                if account and check_password_hash(account['password_hash'],password):
                    cart=session.get('cart',[]); lang=session.get('lang','en'); session.clear(); session.update(role='user',account_id=account['id'],username=name,cart=cart,lang=lang); return redirect(url_for('menu'))
            flash('Invalid login or registration.')
        return render_template('login.html',mode='register' if mode=='register' else 'user')
    @app.post('/logout')
    def logout():
        session.clear(); return redirect(url_for('menu'))
    @app.get('/')
    def menu(): return render_template('menu.html',products=repo.products(),extras=EXTRAS)
    @app.post('/cart/add')
    def add():
        id=request.form.get('id',type=int); extras=request.form.getlist('extras'); quantity=request.form.get('quantity',1,type=int)
        product=repo.product(id)
        if not product or any(e not in EXTRAS for e in extras) or not 1<=quantity<=10 or (product['kind']=='snack' and extras): abort(400)
        cart=session.get('cart',[]); cart.append({'id':id,'extras':extras,'quantity':quantity}); session['cart']=cart
        flash('Added to your cart.'); return redirect(url_for('menu'))
    @app.get('/cart')
    def cart():
        rows=[]
        for index,item in enumerate(session.get('cart',[])):
            p=repo.product(item['id'])
            if p:
                drink=service.drink(p,item['extras']); rows.append(dict(index=index,description=drink.name,unit_price=drink.price,quantity=item['quantity']))
        return render_template(
    'cart.html',
    rows=rows,
    total=service.total(rows, 'regular'),
    student=service.total(rows, 'student'),
    discount15=service.total(rows, 'discount15')
        )
    
    @app.post('/cart/quantity/<int:index>')
    def change_quantity(index):
        items=session.get('cart',[])
        quantity=request.form.get('quantity',type=int)
        if index>=len(items) or quantity is None or not 1<=quantity<=10: abort(400)
        items[index]['quantity']=quantity; session['cart']=items
        return redirect(url_for('cart'))
    @app.post('/cart/remove/<int:index>')
    def remove(index):
        items=session.get('cart',[])
        if index<len(items): items.pop(index); session['cart']=items
        return redirect(url_for('cart'))
    @app.post('/checkout')
    def checkout():
        if session.get('role')!='user': return redirect(url_for('login'))
        branch=request.form.get('branch',type=int)
        if branch not in [b['id'] for b in repo.branches()]: abort(400)
        if request.form.get('payment')=='card' and request.form.get('demo_card')!='test': abort(400)
        try: oid=service.checkout(request.form.get('customer',''),request.form.get('discount','regular'),session.get('cart',[]),request.form.get('payment',''),session['account_id'],branch)
        except ValueError as e: flash(str(e)); return redirect(url_for('cart'))
        session['cart']=[]; return redirect(url_for('order',id=oid))
    @app.get('/orders')
    def orders():
        if session.get('role')=='admin': return render_template('orders.html',orders=repo.orders())
        if session.get('role')!='user': return redirect(url_for('login'))
        return render_template('orders.html',orders=repo.account_orders(session['account_id']))
    @app.get('/orders/<int:id>')
    def order(id):
        o=repo.order(id)
        if not o or (session.get("role")!="admin" and (session.get("role")!="user" or o["account_id"]!=session.get("account_id"))): abort(404)
        items=repo.items(id)
        return render_template('order.html',order=o,items=items,total=service.total(items,o['discount']),notifications=repo.notifications(id))
    @app.get('/admin')
    def admin(): return render_template('admin.html',products=repo.products(),orders=repo.orders())
    @app.post('/admin/product')
    def save_product():
        name=request.form.get('name','').strip(); price=request.form.get('price',type=int); kind=request.form.get('kind'); id=request.form.get('id',type=int)
        if not name or not price or price<1 or kind not in ('espresso','milk','mocha','snack'): abort(400)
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

if __name__=='__main__': create_app().run(debug=False)
