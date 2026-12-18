import webbrowser
import os

PRICES = {
    "chocolate_truffle": 800,
    "red_velvet": 950,
    "eggless_addon": 100,
    "brownie": 60,
    "cupcake_single": 50,
    "cupcake_box_6": 270,
    "cookie_jar": 350
}

REPEAT_CUSTOMERS = {"Anjali", "Farhan", "Kavya"}
MAX_CAKE_KG_PER_DAY = 4.0

orders = [
    {"customer": "Anjali", "date": "Thu 17 Dec", "mode": "Pickup", "status": "Cancelled", "cakes": [{"type": "chocolate_truffle", "kg": 1.0, "eggless": False}], "brownies": 0, "cupcakes": 0, "cookie_jars": 0, "paid": 0},
    {"customer": "Kavya", "date": "Thu 17 Dec", "mode": "Delivery (Jayanagar 4th Block)", "status": "Confirmed", "cakes": [{"type": "chocolate_truffle", "kg": 2.0, "eggless": False}], "brownies": 12, "cupcakes": 0, "cookie_jars": 0, "paid": 1000},
    {"customer": "Imran", "date": "Thu 17 Dec", "mode": "Pickup", "status": "Confirmed", "cakes": [{"type": "red_velvet", "kg": 2.0, "eggless": False}], "brownies": 0, "cupcakes": 0, "cookie_jars": 0, "paid": 0},
    {"customer": "Neha", "date": "Thu 17 Dec", "mode": "Delivery (JP Nagar)", "status": "Pending Capacity Check", "cakes": [{"type": "chocolate_truffle", "kg": 1.0, "eggless": False}], "brownies": 0, "cupcakes": 0, "cookie_jars": 0, "paid": 0},
    {"customer": "Rohit", "date": "Fri 18 Dec", "mode": "Delivery (HSR)", "status": "Confirmed", "cakes": [{"type": "red_velvet", "kg": 0.5, "eggless": True}], "brownies": 0, "cupcakes": 12, "cookie_jars": 0, "paid": 1145},
    {"customer": "Divya", "date": "Sat 19 Dec", "mode": "Delivery (Koramangala)", "status": "Confirmed", "cakes": [], "brownies": 0, "cupcakes": 10, "cookie_jars": 3, "paid": 0},
    {"customer": "Farhan", "date": "TBD", "mode": "TBD", "status": "Pending Clarification", "cakes": [], "brownies": 0, "cupcakes": 0, "cookie_jars": 0, "paid": 0},
    {"customer": "Kiran", "date": "Wed 16 Dec", "mode": "Delivery", "status": "Rejected (Same-day rule)", "cakes": [{"type": "chocolate_truffle", "kg": 1.0, "eggless": False}], "brownies": 0, "cupcakes": 0, "cookie_jars": 0, "paid": 0}
]

replies_needed = [
    ("Imran (17:00 - NEW)", "Updated your order to 2 kg Red Velvet for tomorrow (pickup), Imran! Your revised total is Rs 1,900."),
    ("Neha (17:20 - NEW)", "Hi Neha! I've hit my 4 kg daily cake baking limit for tomorrow (Thu 17 Dec). Can I deliver your 1 kg chocolate truffle cake on Friday, 18 Dec instead? Total is Rs 880 (incl. Rs 80 delivery)."),
    ("Rohit (17:45 - NEW)", "Received your full payment of Rs 1,145, Rohit! Your order is confirmed for Friday delivery to HSR."),
    ("Farhan (09:40)", "Hi Farhan! Could you please remind me what you ordered last time and which day/mode you need it for?"),
    ("Sneha (10:30)", "Hi Sneha! Let me know which item you're looking for so I can check if I can make a gluten-free version for you."),
    ("Anjali (13:05)", "No problem at all, Anjali! I have cancelled your 1 kg chocolate truffle cake for tomorrow."),
    ("Kiran (14:30)", "Hi Kiran, I need 24 hours' notice for orders so I can't deliver today at 7 PM. Would tomorrow work instead?"),
    ("Kavya (16:10)", "Received Rs 1,000 on GPay, Kavya! Your order for tomorrow is confirmed. Balance due on delivery: Rs 1,088.")
]

def calculate_cupcake_cost(qty):
    return ((qty // 6) * PRICES["cupcake_box_6"]) + ((qty % 6) * PRICES["cupcake_single"])

def generate_web_dashboard():
    order_rows, billing_rows, baking_by_date, daily_cake_committed = [], [], {}, {}

    for o in orders:
        item_desc, cake_kg_total, raw_total = [], 0.0, 0
        for c in o["cakes"]:
            rate = PRICES[c["type"]] + (PRICES["eggless_addon"] if c["eggless"] else 0)
            raw_total += c["kg"] * rate
            cake_kg_total += c["kg"]
            item_desc.append(f"{c['kg']}kg {c['type'].replace('_', ' ').title()}{' (Eggless)' if c['eggless'] else ''}")

        if o["brownies"] > 0:
            raw_total += o["brownies"] * PRICES["brownie"]
            item_desc.append(f"{o['brownies']} Brownies")
        if o["cupcakes"] > 0:
            raw_total += calculate_cupcake_cost(o["cupcakes"])
            item_desc.append(f"{o['cupcakes']} Cupcakes")
        if o["cookie_jars"] > 0:
            raw_total += o["cookie_jars"] * PRICES["cookie_jar"]
            item_desc.append(f"{o['cookie_jars']} Cookie Jars")

        items_str = ", ".join(item_desc) if item_desc else "Unspecified"
        status, d = o["status"], o["date"]

        if status in ["Confirmed", "Pending Capacity Check"]:
            current_kg = daily_cake_committed.get(d, 0.0)
            if current_kg + cake_kg_total > MAX_CAKE_KG_PER_DAY:
                status = f"Rejected (Exceeds {MAX_CAKE_KG_PER_DAY}kg daily limit)"
            else:
                status = "Confirmed"
                daily_cake_committed[d] = current_kg + cake_kg_total

        order_rows.append((o["customer"], items_str, d, o["mode"], status))

        if status == "Confirmed":
            discount = int(0.10 * raw_total) if o["customer"] in REPEAT_CUSTOMERS else 0
            discounted_items = raw_total - discount
            is_delivery = "Delivery" in o["mode"]
            delivery_fee = 0 if (not is_delivery or discounted_items >= 1500) else 80
            final_bill = int(discounted_items + delivery_fee)
            due = final_bill - o["paid"]
            billing_rows.append((o["customer"], int(raw_total), discount, delivery_fee, final_bill, o["paid"], due))

            if d not in baking_by_date:
                baking_by_date[d] = {"cake_kg": 0.0, "items": []}
            baking_by_date[d]["cake_kg"] += cake_kg_total
            baking_by_date[d]["items"].append(f"{items_str} ({o['customer']})")

    tot_rev = sum(r[4] for r in billing_rows)
    tot_paid = sum(r[5] for r in billing_rows)
    tot_due = sum(r[6] for r in billing_rows)

    def badge(st):
        if "Confirmed" in st:
            return f'<span class="badge ok">{st}</span>'
        if "Rejected" in st or "Cancelled" in st:
            return f'<span class="badge err">{st}</span>'
        return f'<span class="badge warn">{st}</span>'

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Meera's Solopreneur OS</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; padding: 24px; }}
  .container {{ max-width: 1050px; margin: auto; }}
  h1 {{ margin: 0 0 4px 0; font-size: 24px; }}
  .sub {{ color: #64748b; margin-bottom: 20px; font-size: 14px; }}
  .kpis {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; margin-bottom: 24px; }}
  .card {{ background: white; padding: 16px 20px; border-radius: 10px; box-shadow: 0 1px 3px rgba(0,0,0,0.08); }}
  .kpi-title {{ font-size: 12px; text-transform: uppercase; color: #64748b; font-weight: 600; }}
  .kpi-val {{ font-size: 24px; font-weight: 700; margin-top: 4px; }}
  h2 {{ font-size: 16px; margin: 24px 0 10px 0; color: #1e293b; }}
  table {{ width: 100%; border-collapse: collapse; background: white; border-radius: 10px; overflow: hidden; box-shadow: 0 1px 3px rgba(0,0,0,0.08); font-size: 14px; }}
  th, td {{ padding: 11px 14px; text-align: left; border-bottom: 1px solid #e2e8f0; }}
  th {{ background: #f1f5f9; font-weight: 600; color: #334155; }}
  .badge {{ padding: 4px 8px; border-radius: 6px; font-size: 12px; font-weight: 600; }}
  .ok {{ background: #dcfce7; color: #166534; }}
  .err {{ background: #fee2e2; color: #991b1b; }}
  .warn {{ background: #fef3c7; color: #92400e; }}
  .reply-box {{ background: white; padding: 12px 16px; border-radius: 8px; margin-bottom: 8px; border-left: 4px solid #3b82f6; box-shadow: 0 1px 2px rgba(0,0,0,0.05); font-size: 14px; }}
</style>
</head>
<body>
<div class="container">
  <h1>Meera's Solopreneur OS — Evening Plan</h1>
  <div class="sub">Generated from WhatsApp Messages (Wed, 16 Dec — Updated through 17:45)</div>

  <div class="kpis">
    <div class="card"><div class="kpi-title">Total Confirmed Revenue</div><div class="kpi-val">Rs {tot_rev:,}</div></div>
    <div class="card"><div class="kpi-title">Total Amount Paid</div><div class="kpi-val" style="color:#16a34a;">Rs {tot_paid:,}</div></div>
    <div class="card"><div class="kpi-title">Total Balance Due</div><div class="kpi-val" style="color:#dc2626;">Rs {tot_due:,}</div></div>
  </div>

  <h2>1. Order Table</h2>
  <table>
    <tr><th>Customer</th><th>Items</th><th>Date</th><th>Pickup / Delivery</th><th>Status</th></tr>
    {''.join(f"<tr><td><b>{r[0]}</b></td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{badge(r[4])}</td></tr>" for r in order_rows)}
  </table>

  <h2>2. Bills & Dues (Confirmed Orders)</h2>
  <table>
    <tr><th>Customer</th><th>Items Subtotal</th><th>Repeat Discount</th><th>Delivery Fee</th><th>Final Bill</th><th>Paid</th><th>Due</th></tr>
    {''.join(f"<tr><td><b>{r[0]}</b></td><td>Rs {r[1]}</td><td>-Rs {r[2]}</td><td>Rs {r[3]}</td><td><b>Rs {r[4]}</b></td><td>Rs {r[5]}</td><td><b>Rs {r[6]}</b></td></tr>" for r in billing_rows)}
  </table>

  <h2>3. Daily Baking Plan (4.0 kg / Day Limit)</h2>
  <table>
    <tr><th>Date</th><th>Cake Weight</th><th>Capacity Status</th><th>Items to Bake</th></tr>
    {''.join(f"<tr><td><b>{d}</b></td><td>{info['cake_kg']} kg</td><td>{badge('OK (' + str(info['cake_kg']) + '/4.0 kg)') if info['cake_kg'] <= 4.0 else badge('OVER CAPACITY')}</td><td>{' + '.join(info['items'])}</td></tr>" for d, info in baking_by_date.items())}
  </table>

  <h2>4. Draft Replies Needed ({len(replies_needed)})</h2>
  {''.join(f'<div class="reply-box"><b>{s}:</b> "{m}"</div>' for s, m in replies_needed)}
</div>
</body>
</html>"""

    file_path = os.path.abspath("dashboard.html")
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(html)
    print("SUCCESS! Dashboard saved to:", file_path)
    webbrowser.open("file:///" + file_path.replace("\\", "/"))

generate_web_dashboard()
