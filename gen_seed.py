import random, hashlib
from datetime import datetime, timedelta
random.seed(42)
out=["USE ecommerce_db;\n"]
first=["Arun","Priya","Karthik","Divya","Vignesh","Meena","Suresh","Lakshmi","Ravi","Anitha","Harish","Kavya","Manoj","Swathi","Dinesh","Nithya","Prakash","Revathi","Gokul","Janani","Bala","Deepa","Naveen","Sandhya"]
last=["Kumar","Raj","Subramanian","Devi","Murugan","Iyer","Selvam","Nair","Pillai","Krishnan"]
cities=[("Chennai","Tamil Nadu","600001"),("Coimbatore","Tamil Nadu","641001"),("Madurai","Tamil Nadu","625001"),("Bengaluru","Karnataka","560001"),("Hyderabad","Telangana","500001"),("Karur","Tamil Nadu","639001")]
def q(s): return "'"+s.replace("'","''")+"'"
# customers
N=22; custs=[]
rows=[]
for i in range(1,N+1):
    n=f"{first[i-1]} {random.choice(last)}"
    e=f"{first[i-1].lower()}{i}@example.com"
    ph="9"+"".join(random.choice("0123456789") for _ in range(9))
    d=datetime(2025,1,1)+timedelta(days=random.randint(0,300))
    rows.append(f"({q(n)},{q(e)},{q(hashlib.sha256(e.encode()).hexdigest())},{q(ph)},{q(str(d))})")
out.append("INSERT INTO customers(full_name,email,password_hash,phone,created_at) VALUES\n"+",\n".join(rows)+";\n")
# addresses
rows=[];addr={}
aid=0
for c in range(1,N+1):
    for k in range(random.choice([1,1,2])):
        aid+=1; ct=random.choice(cities)
        rows.append(f"({c},{q(str(random.randint(1,99))+', Gandhi Street')},{q(ct[0])},{q(ct[1])},{q(ct[2])})")
        addr.setdefault(c,[]).append(aid)
out.append("INSERT INTO addresses(customer_id,line1,city,state,pincode) VALUES\n"+",\n".join(rows)+";\n")
# categories
cats=["Electronics","Fashion","Home & Kitchen","Books","Sports","Beauty"]
out.append("INSERT INTO categories(name,parent_id) VALUES\n"+",\n".join(f"({q(c)},NULL)" for c in cats)+",\n('Mobiles',1),('Laptops',1),('Men Clothing',2),('Women Clothing',2);\n")
# products: (cat_id, name, price)
prods=[(7,"Redmi Note 13",17999),(7,"Samsung Galaxy M35",19999),(7,"OnePlus Nord CE4",24999),(8,"HP 15s Laptop",45999),(8,"Lenovo IdeaPad Slim 3",42999),
(1,"boAt Rockerz 450 Headphones",1499),(1,"Mi Power Bank 20000mAh",1999),(1,"Noise ColorFit Smartwatch",2499),(1,"Logitech Wireless Mouse",799),(1,"JBL Go 3 Speaker",2999),
(9,"Cotton Casual Shirt",899),(9,"Slim Fit Jeans",1499),(9,"Formal Trousers",1199),(10,"Cotton Kurti",799),(10,"Silk Saree",3499),
(2,"Running Shoes",2199),(2,"Leather Wallet",599),(2,"Backpack 30L",1299),
(3,"Prestige Pressure Cooker 5L",1899),(3,"Non-stick Cookware Set",2499),(3,"Mixer Grinder 750W",3299),(3,"Bedsheet Double Cotton",999),(3,"Water Bottle Steel 1L",449),
(4,"Atomic Habits",499),(4,"Clean Code",1099),(4,"Java: The Complete Reference",899),(4,"Database System Concepts",1299),(4,"Wings of Fire",299),
(5,"Cricket Bat (English Willow)",3999),(5,"Yoga Mat",699),(5,"Badminton Racket Pair",1599),(5,"Dumbbell Set 10kg",1799),(5,"Football Size 5",799),
(6,"Face Wash 100ml",249),(6,"Sunscreen SPF 50",499),(6,"Hair Oil 200ml",199),(6,"Moisturizer 200ml",349),(6,"Perfume 100ml",1299),
(1,"USB-C Fast Charger 33W",899),(1,"Bluetooth Earbuds",1299)]
stock=[random.randint(5,120) for _ in prods]
for i in (5,18,33): stock[i]=random.randint(2,8)   # low stock items for report
rows=[f"({c},{q(n)},{q('Quality '+n.lower())},{p},{s})" for (c,n,p),s in zip(prods,stock)]
out.append("INSERT INTO products(category_id,name,description,price,stock) VALUES\n"+",\n".join(rows)+";\n")
# orders
orders=[];items=[];pays=[];oid=0
statuses=["DELIVERED"]*6+["SHIPPED","PAID","CANCELLED"]
for _ in range(85):
    oid+=1; c=random.randint(1,N) if random.random()<0.85 else random.randint(1,12)
    a=random.choice(addr[c]); st=random.choice(statuses)
    d=datetime(2026,1,1)+timedelta(days=random.randint(0,340),hours=random.randint(8,22),minutes=random.randint(0,59))
    chosen=random.sample(range(len(prods)),random.randint(1,4)); tot=0
    for pi in chosen:
        qn=random.randint(1,3); price=prods[pi][2]; tot+=qn*price
        items.append(f"({oid},{pi+1},{qn},{price})")
    orders.append(f"({c},{a},'{st}',{tot},{q(str(d))})")
    m=random.choice(["UPI","UPI","CARD","NETBANKING","COD"])
    ps="FAILED" if st=="CANCELLED" else ("PENDING" if st=="PAID" and m=="COD" else "SUCCESS")
    pays.append(f"({oid},'{m}','{ps}',"+("NULL" if ps!="SUCCESS" else q(str(d+timedelta(minutes=3))))+")")
out.append("INSERT INTO orders(customer_id,address_id,status,total_amount,ordered_at) VALUES\n"+",\n".join(orders)+";\n")
out.append("INSERT INTO order_items(order_id,product_id,quantity,unit_price) VALUES\n"+",\n".join(items)+";\n")
out.append("INSERT INTO payments(order_id,method,status,paid_at) VALUES\n"+",\n".join(pays)+";\n")
# reviews
cm=["Great value","Works well","Average","Not as expected","Loved it","Good quality"]
seen=set();rows=[]
for _ in range(70):
    p=random.randint(1,len(prods));c=random.randint(1,N)
    if (p,c) in seen: continue
    seen.add((p,c)); rows.append(f"({p},{c},{random.choice([3,4,4,5,5,2,1])},{q(random.choice(cm))})")
out.append("INSERT INTO reviews(product_id,customer_id,rating,comment) VALUES\n"+",\n".join(rows)+";\n")
open("seed.sql","w").write("\n".join(out))
print(len(orders),len(items),len(rows))
