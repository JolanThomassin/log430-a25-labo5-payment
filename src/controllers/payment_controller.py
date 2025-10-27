"""
Payment controller
SPDX - License - Identifier: LGPL - 3.0 - or -later
Auteurs : Gabriel C. Ullmann, Fabio Petrillo, 2025
"""
import numbers
import requests
from commands.write_payment import create_payment, update_status_to_paid
from queries.read_payment import get_payment_by_id

def get_payment(payment_id):
    return get_payment_by_id(payment_id)

def add_payment(request):
    """ Add payment based on given params """
    payload = request.get_json() or {}
    user_id = payload.get('user_id')
    order_id = payload.get('order_id')
    total_amount = payload.get('total_amount')
    result = create_payment(order_id, user_id, total_amount)
    if isinstance(result, numbers.Number):
        return {"payment_id": result}
    else:
        return {"error": str(result)}
    
def process_payment(payment_id, credit_card_data):
    """ Process payment with given ID, notify store_manager system that the order is paid """
    # Simulation du traitement de carte de crédit
    _process_credit_card_payment(credit_card_data)

    # Si le paiement est réussi, mettre à jour les statuts de la commande
    # Ensuite, faire la mise à jour de la commande dans le Store Manager (en utilisant l'order_id)
    update_result = update_status_to_paid(payment_id)
    order_id = update_result["order_id"]

    try:
        orders_url = f"http://api-gateway:8080/store-api/orders"
        payload = {
            "order_id": order_id,
            "is_paid": True
        }
        response = requests.put(orders_url, json=payload, timeout=5)

        if response.status_code == 200:
            print(f"Updated order {update_result['order_id']} to paid -> {update_result}")
        else:
            print(f"Failed to update order {order_id}: {response.status_code} - {response.text}")

    except Exception as e:
        print(f"Could not update order {order_id} in store_manager: {e}")

    result = {
        "order_id": update_result["order_id"],
        "payment_id": update_result["payment_id"],
        "is_paid": update_result["is_paid"]
    }

    return result
    
def _process_credit_card_payment(payment_data):
    """ Placeholder method for simulated credit card payment """
    print(payment_data.get('cardNumber'))
    print(payment_data.get('cardCode'))
    print(payment_data.get('expirationDate'))