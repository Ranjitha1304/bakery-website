def cart_count(request):
    cart = request.session.get('cart', [])
    return {
        'cart_item_count': len(cart),
        'cart_items': cart  # Optional: if you need cart items in other templates
    }