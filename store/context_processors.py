from .models import Cart

def cart_count(request):

    if request.user.is_authenticated:

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        count = sum(item.quantity for item in cart.items.all())

    else:

        guest_cart = request.session.get("guest_cart", {})

        count = sum(guest_cart.values())

    return {
        "cart_count": count
    }