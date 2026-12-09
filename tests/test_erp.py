def test_health_and_dashboard(client):
    assert client.get('/health').json()['status'] == 'ok'
    d=client.get('/api/dashboard').json()
    assert d['products'] >= 1 and d['customers'] >= 1

def test_create_product_and_duplicate_sku(client):
    payload={"sku":"TEST-1","name":"Test Item","category":"Test","unit_price":10,"stock_qty":8,"reorder_level":2}
    r=client.post('/api/products',json=payload)
    assert r.status_code==201
    assert r.json()['stock_qty']==8
    assert client.post('/api/products',json=payload).status_code==409

def test_order_complete_deducts_stock(client):
    customer=client.get('/api/customers').json()[0]
    product=next(p for p in client.get('/api/products').json() if p['sku']=='MOU-001')
    before=product['stock_qty']
    order=client.post('/api/orders',json={"customer_id":customer['id'],"items":[{"product_id":product['id'],"quantity":2}]}).json()
    r=client.post(f"/api/orders/{order['id']}/complete")
    assert r.status_code==200 and r.json()['status']=='completed'
    after=next(p for p in client.get('/api/products').json() if p['id']==product['id'])['stock_qty']
    assert after==before-2

def test_cancel_completed_order_restores_stock(client):
    customer=client.get('/api/customers').json()[0]
    product=next(p for p in client.get('/api/products').json() if p['sku']=='MOU-001')
    before=product['stock_qty']
    order=client.post('/api/orders',json={"customer_id":customer['id'],"items":[{"product_id":product['id'],"quantity":1}]}).json()
    client.post(f"/api/orders/{order['id']}/complete")
    r=client.post(f"/api/orders/{order['id']}/cancel")
    assert r.status_code==200
    after=next(p for p in client.get('/api/products').json() if p['id']==product['id'])['stock_qty']
    assert after==before

def test_reject_insufficient_stock(client):
    customer=client.get('/api/customers').json()[0]
    product=next(p for p in client.get('/api/products').json() if p['sku']=='KEY-001')
    r=client.post('/api/orders',json={"customer_id":customer['id'],"items":[{"product_id":product['id'],"quantity":999}]})
    assert r.status_code==400

def test_customer_create(client):
    r=client.post('/api/customers',json={"name":"New Customer","email":"new@example.com","phone":"123"})
    assert r.status_code==201 and r.json()['name']=="New Customer"
