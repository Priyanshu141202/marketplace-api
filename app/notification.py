import time

def send_order_confirmation(email: str, order_id: int, total_price: float):
    time.sleep(3)  # simulate a slow operation, e.g. calling an email API
    print(f"[EMAIL SENT] Order #{order_id} confirmed for {email} - Total: ${total_price}")