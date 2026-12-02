from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import AddressForm
from django.http import JsonResponse
from .models import (
    Product,
    Category,
    ProductImage,
    Review,
    Cart,
    CartItem,
    Address,
    Order,
    OrderItem,
)


# ================= HOME =================

def home(request):

    products = Product.objects.all()

    logo_categories = Category.objects.filter(category_type="logo")
    shop_categories = Category.objects.filter(category_type="shop")
    featured_categories = Category.objects.filter(category_type="featured")

    # Cart Count
    if request.user.is_authenticated:

        try:
            cart = Cart.objects.get(user=request.user)
            cart_count = cart.items.count()
        except Cart.DoesNotExist:
            cart_count = 0

        # Wishlist Count
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            wishlist_count = WishlistItem.objects.filter(
              wishlist=wishlist
            ).count()           
        except Wishlist.DoesNotExist:
            wishlist_count = 0

    else:

        guest_cart = request.session.get("guest_cart", {})
        cart_count = len(guest_cart)

        guest_wishlist = request.session.get("guest_wishlist", [])
        wishlist_count = len(guest_wishlist)

    return render(request, "home.html", {
        "products": products,
        "logo_categories": logo_categories,
        "shop_categories": shop_categories,
        "featured_categories": featured_categories,
        "cart_count": cart_count,
        "wishlist_count": wishlist_count,
    })


# ================= DYNAMIC CATEGORY PAGE =================

def category_page(request, category_name):

    category = get_object_or_404(Category, name=category_name)

    products = Product.objects.filter(category=category)

    return render(request, "category.html", {
        "category": category,
        "products": products,
        "title": category.name,
    })
# ================= ALL PRODUCTS =================

def product(request):

    products = Product.objects.all()

    return render(request, "product.html", {
        "products": products
    })



def product_details(request, id):

    product = get_object_or_404(Product, id=id)

    images = ProductImage.objects.filter(product=product)

    related_products = Product.objects.filter(
        category=product.category
    ).exclude(id=product.id)[:4]

    # Save Review
    if request.method == "POST":

        name = request.POST.get("name")
        rating = int(request.POST.get("rating"))
        comment = request.POST.get("comment")

        Review.objects.create(
            product=product,
            name=name,
            rating=rating,
            comment=comment
        )

        return redirect("product_details", id=product.id)

    # Get Reviews
    reviews = Review.objects.filter(product=product).order_by("-created_at")

    # Rating Count
    five = reviews.filter(rating=5).count()
    four = reviews.filter(rating=4).count()
    three = reviews.filter(rating=3).count()
    two = reviews.filter(rating=2).count()
    one = reviews.filter(rating=1).count()

    total_reviews = reviews.count()

    # Average Rating
    if total_reviews > 0:

        average_rating = (
            (five * 5) +
            (four * 4) +
            (three * 3) +
            (two * 2) +
            (one * 1)
        ) / total_reviews

        five_percent = (five * 100) / total_reviews
        four_percent = (four * 100) / total_reviews
        three_percent = (three *100) / total_reviews
        two_percent = (two * 100) / total_reviews
        one_percent = (one * 100) / total_reviews

    else:

        average_rating = 0

        five_percent = 0
        four_percent = 0
        three_percent = 0
        two_percent = 0
        one_percent = 0

    # Recently Viewed
        
    request.session["last_product"] = product.id

    recent_products = Product.objects.exclude(
    id=product.id
    )[:4]


# ================= CART =================

    cart_product_ids = []

    if request.user.is_authenticated:

       try:

           cart = Cart.objects.get(user=request.user)

           cart_product_ids = list(
           cart.items.values_list("product_id", flat=True)
        )

       except Cart.DoesNotExist:

        pass

    else:

     guest_cart = request.session.get("guest_cart", {})

     cart_product_ids = [
        int(pid) for pid in guest_cart.keys()
    ]

# ================= WISHLIST =================

    in_wishlist = False

    if request.user.is_authenticated:

        wishlist, created = Wishlist.objects.get_or_create(
            user=request.user
        )

        in_wishlist = WishlistItem.objects.filter(
            wishlist=wishlist,
            product=product
        ).exists()

    else:

        guest_wishlist = request.session.get("guest_wishlist", [])

        if product.id in guest_wishlist:
            in_wishlist = True


    return render(request, "product_details.html", {

        "product": product,
        "in_wishlist": in_wishlist,
        "images": images,
        "related_products": related_products,
        "recent_products": recent_products,
        "cart_product_ids": cart_product_ids,

        "reviews": reviews,

        "average_rating": average_rating,

        "five": five,
        "four": four,
        "three": three,
        "two": two,
        "one": one,

        "five_percent": five_percent,
        "four_percent": four_percent,
        "three_percent": three_percent,
        "two_percent": two_percent,
        "one_percent": one_percent,

        "total_reviews": total_reviews,

    })


# ================= REGISTER =================

def register(request):

    if request.method == "POST":

        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect("register")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect("register")

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("register")

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        messages.success(request, "Registration Successful. Please Login.")
        return redirect("login")

    return render(request, "register.html")


# ================= LOGIN =================


def login_user(request):

    if request.method == "POST":

        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:

            login(request, user)

            # Merge Guest Cart
            guest_cart = request.session.get("guest_cart", {})

            if guest_cart:

                cart, created = Cart.objects.get_or_create(
                    user=user
                )

                for product_id, quantity in guest_cart.items():

                    product = Product.objects.get(id=product_id)

                    cart_item, created = CartItem.objects.get_or_create(
                        cart=cart,
                        product=product
                    )

                    if created:
                        cart_item.quantity = quantity
                    else:
                        cart_item.quantity += quantity

                    cart_item.save()

                del request.session["guest_cart"]

            next_url = request.GET.get("next")

            if next_url:
                return redirect(next_url)

            return redirect("home")

        else:

            messages.error(
                request,
                "Invalid Username or Password"
            )

    return render(request, "login.html")

def logout_user(request):

    logout(request)

    request.session.flush()

    messages.success(
        request,
        "Logged out successfully."
    )

    return redirect("home")

# ================= ADD TO CART =================

from django.contrib.auth.decorators import login_required

def add_to_cart(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    # Guest User
    if not request.user.is_authenticated:

        cart = request.session.get("guest_cart", {})

        product_id = str(product_id)

        if product_id in cart:
            cart[product_id] += 1
        else:
            cart[product_id] = 1

        request.session["guest_cart"] = cart

        #messages.success(
           # request,
            #"Product added to cart."
        #)

        return redirect("cart")

    # Logged-in User

    cart, created = Cart.objects.get_or_create(
        user=request.user
    )

    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product
    )

    if not created:

        cart_item.quantity += 1

        cart_item.save()

    messages.success(
        request,
        "Product added to cart."
    )

    return redirect("cart")
# ================= CART =================
def cart(request):

    cart_items = []

    total = 0
    total_old_price = 0

    # -------------------------
    # LOGGED-IN USER
    # -------------------------

    if request.user.is_authenticated:

        cart, created = Cart.objects.get_or_create(
            user=request.user
        )

        items = cart.items.all()

        for item in items:

            cart_items.append(item)

            total += item.total_price
            total_old_price += item.total_old_price

    # -------------------------
    # GUEST USER
    # -------------------------

    else:

        guest_cart = request.session.get("guest_cart", {})

        for product_id, quantity in guest_cart.items():

            product = Product.objects.get(id=product_id)

            class GuestItem:
                pass

            item = GuestItem()

            item.product = product
            item.quantity = quantity

            item.total_price = product.price * quantity

            if product.old_price:

                item.total_old_price = product.old_price * quantity

                item.saved_amount = (
                    product.old_price - product.price
                ) * quantity

                item.discount_percent = round(
                    (
                        (product.old_price - product.price)
                        / product.old_price
                    ) * 100
                )

                total_old_price += product.old_price * quantity

            else:

                item.total_old_price = item.total_price
                item.saved_amount = 0
                item.discount_percent = 0

                total_old_price += product.price * quantity

            cart_items.append(item)

            total += item.total_price

    total_discount = total_old_price - total

    return render(
        request,
        "cart.html",
        {
            "cart_items": cart_items,
            "total": total,
            "total_old_price": total_old_price,
            "total_discount": total_discount,
        }
    )

def increase_quantity(request, product_id):

    # Logged-in User
    if request.user.is_authenticated:

        cart = Cart.objects.get(user=request.user)

        item = CartItem.objects.get(
            cart=cart,
            product_id=product_id
        )

        item.quantity += 1
        item.save()

    # Guest User
    else:

        cart = request.session.get("guest_cart", {})

        product_id = str(product_id)

        if product_id in cart:
            cart[product_id] += 1

        request.session["guest_cart"] = cart

    return redirect("cart")



def decrease_quantity(request, product_id):

    if request.user.is_authenticated:

        cart = Cart.objects.get(user=request.user)

        item = CartItem.objects.get(
            cart=cart,
            product_id=product_id
        )

        if item.quantity > 1:

            item.quantity -= 1
            item.save()

        else:

            item.delete()

    else:

        cart = request.session.get("guest_cart", {})

        product_id = str(product_id)

        if product_id in cart:

            if cart[product_id] > 1:

                cart[product_id] -= 1

            else:

                del cart[product_id]

        request.session["guest_cart"] = cart

    return redirect("cart")


def remove_cart_item(request, product_id):

    if request.user.is_authenticated:

        cart = Cart.objects.get(user=request.user)

        CartItem.objects.filter(
            cart=cart,
            product_id=product_id
        ).delete()

    else:

        cart = request.session.get("guest_cart", {})

        product_id = str(product_id)

        if product_id in cart:

            del cart[product_id]

        request.session["guest_cart"] = cart

    return redirect("cart")

@login_required(login_url="login")

@login_required(login_url="login")
def checkout(request):

    # ==================================================
    # BUY NOW CHECKOUT
    # ==================================================

    buy_now_product_id = request.session.get(
        "buy_now_product"
    )
    if request.GET.get("from") == "cart":
     request.session.pop("buy_now_product", None)
     request.session.pop("buy_now_quantity", None)
     request.session.pop("buy_now", None)

    if buy_now_product_id:

        product = get_object_or_404(
            Product,
            id=buy_now_product_id
        )

        quantity = request.session.get(
            "buy_now_quantity",
            1
        )

        item_total = product.price * quantity

        if product.old_price:
            old_total = product.old_price * quantity
        else:
            old_total = item_total

        cart_items = [{
            "product": product,
            "quantity": quantity,
            "total_price": item_total,
            "total_old_price": old_total,
        }]

        total = item_total
        total_old_price = old_total

    # ==================================================
    # NORMAL CART CHECKOUT
    # ==================================================

    else:

        cart = Cart.objects.filter(
            user=request.user
        ).first()

        if not cart or not cart.items.exists():

            messages.warning(
                request,
                "Your cart is empty."
            )

            return redirect("cart")

        cart_items = cart.items.select_related(
            "product"
        )

        total = 0
        total_old_price = 0

        for item in cart_items:

            total += item.total_price
            total_old_price += item.total_old_price

    total_discount = total_old_price - total


# ==================================================
# ADDRESSES
# ==================================================

    addresses = Address.objects.filter(
    user=request.user
)

    address = addresses.filter(
    is_default=True
).first()

    return render(
        request,
        "checkout.html",
        {
            "cart_items": cart_items,
            "address": address,
            "addresses": addresses,
            "total": total,
            "total_old_price": total_old_price,
            "total_discount": total_discount,
        }
    )

@login_required(login_url="login")
def buy_now(request, product_id):

    product = get_object_or_404(
        Product,
        id=product_id
    )

    quantity = int(
        request.GET.get("quantity", 1)
    )

    if quantity < 1:
        quantity = 1

    if product.stock <= 0:
        messages.error(
            request,
            f"{product.name} is Out of Stock."
        )
        return redirect("product_details", product_id)

    if quantity > product.stock:
        messages.warning(
            request,
            f"Only {product.stock} item(s) of {product.name} are available."
        )
        return redirect("product_details", product_id)

    request.session["buy_now_product"] = product.id
    request.session["buy_now_quantity"] = quantity

    request.session.modified = True

    return redirect("checkout")

@login_required(login_url="login")
def place_order(request):

    if request.method != "POST":
        return redirect("checkout")

    # ==================================================
    # GET DEFAULT ADDRESS
    # ==================================================

    address = Address.objects.filter(
        user=request.user,
        is_default=True
    ).first()

    if not address:

        messages.warning(
            request,
            "Please add a delivery address."
        )

        return redirect("add_address")

    # ==================================================
    # BUY NOW ORDER
    # ==================================================

    buy_now_product_id = None

    if request.POST.get("from_cart") != "1":
     buy_now_product_id = request.session.get(
        "buy_now_product"
    )
    if buy_now_product_id:

        product = get_object_or_404(
            Product,
            id=buy_now_product_id
        )

        quantity = request.session.get(
            "buy_now_quantity",
            1
        )
                # Check stock BEFORE creating order
        if product.stock <= 0:

            messages.error(
                request,
                f"{product.name} is Out of Stock."
            )

            return redirect("cart")

        elif quantity > product.stock:

            messages.warning(
                request,
                f"Only {product.stock} item(s) of {product.name} are available."
            )

            return redirect("cart")

        total = product.price * quantity

        # Create Order
        order = Order.objects.create(
            user=request.user,
            address=address,
            total_amount=total,
            payment_method="COD",
            status="Pending"
        )
        # Create Order Item
        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            price=product.price
        )

        # Reduce stock
        product.stock -= quantity
        product.save()

        # Remove only the purchased product from the cart
        cart = Cart.objects.filter(user=request.user).first()

        if cart:
          cart.items.filter(product=product).delete()

        # Remove Buy Now session
        request.session.pop(
            "buy_now_product",
            None
        )

        request.session.pop(
            "buy_now_quantity",
            None
        )

        return redirect(
            "order_success",
            order.id
        )

    # ==================================================
    # NORMAL CART ORDER
    # ==================================================

    cart = Cart.objects.filter(
        user=request.user
    ).first()

    if not cart or not cart.items.exists():

        messages.warning(
            request,
            "Your cart is empty."
        )

        return redirect("cart")

    cart_items = cart.items.select_related(
        "product"
    )

    # ==================================================
    # CHECK STOCK FOR ALL ITEMS FIRST
    # ==================================================
    for item in cart_items:

     if item.product.stock <= 0:

        messages.error(
            request,
            f"{item.product.name} is Out of Stock."
        )

        return redirect("cart")

     elif item.quantity > item.product.stock:

        messages.warning(
            request,
            f"Only {item.product.stock} item(s) of {item.product.name} are available."
        )

        return redirect("cart")
    

    # ==================================================
    # CALCULATE TOTAL
    # ==================================================

    total = 0

    for item in cart_items:

        total += item.total_price

    # ==================================================
    # CREATE ORDER
    # ==================================================

    order = Order.objects.create(
        user=request.user,
        address=address,
        total_amount=total,
        payment_method="COD",
        status="Pending"
    )

    # ==================================================
    # CREATE ORDER ITEMS + REDUCE STOCK
    # ==================================================

    for item in cart_items:

        OrderItem.objects.create(
            order=order,
            product=item.product,
            quantity=item.quantity,
            price=item.product.price
        )

        # Reduce stock
        item.product.stock -= item.quantity
        item.product.save()

    # ==================================================
    # CLEAR CART
    # ==================================================

    cart.items.all().delete()

    return redirect(
        "order_success",
        order.id
    )

@login_required(login_url="login")
def order_success(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    return render(
        request,
        "order_success.html",
        {
            "order": order
        }
    )

@login_required
def add_address(request):

    if request.method == "POST":

        form = AddressForm(request.POST)

        if form.is_valid():

            Address.objects.filter(
                user=request.user
            ).update(
                is_default=False
            )

            address = form.save(commit=False)

            address.user = request.user

            address.is_default = True

            address.save()

            messages.success(
                request,
                "Address Added Successfully."
            )

            return redirect("checkout")

    else:

        form = AddressForm()

    return render(
        request,
        "add_address.html",
        {
            "form": form
        }
    )

@login_required(login_url="login")
def update_address(request, address_id):

    address = get_object_or_404(
        Address,
        id=address_id,
        user=request.user
    )

    if request.method == "POST":

        form = AddressForm(
            request.POST,
            instance=address
        )

        if form.is_valid():

            Address.objects.filter(
                user=request.user
            ).update(
                is_default=False
            )

            address = form.save(commit=False)

            address.user = request.user
            address.is_default = True

            address.save()

            messages.success(
                request,
                "Address updated successfully."
            )

            return redirect("checkout")

    else:

        form = AddressForm(
            instance=address
        )

    return render(
        request,
        "update_address.html",
        {
            "form": form,
            "address": address,
        }
    )

from django.db.models import Q

def search_products(request):

    query = request.GET.get("q", "")

    products = Product.objects.filter(
        Q(name__icontains=query) |
        Q(category__name__icontains=query)
    )

    return render(
        request,
        "search_results.html",
        {
            "query": query,
            "products": products,
        }
    )

def search_suggestions(request):

    query = request.GET.get("q", "")

    products = Product.objects.filter(
        name__icontains=query
    )[:8]

    data = []

    for product in products:

        data.append({

    "id": product.id,

    "name": product.name,

    "price": str(product.price),

    "image": product.image.url,

    "category": product.category.name,

})

    return JsonResponse(data, safe=False)



from .models import Feedback

def feedback(request):

    if request.method == "POST":

        Feedback.objects.create(

            name=request.POST.get("name"),

            email=request.POST.get("email"),

            subject=request.POST.get("subject"),

            message=request.POST.get("message"),

            rating=request.POST.get("rating"),

        )

        messages.success(
            request,
            "Thank you for your feedback ❤️"
        )

        return redirect("feedback")

    return render(request, "feedback.html")

from django.contrib import messages
from .models import Wishlist, WishlistItem


# =========================
# ADD TO WISHLIST
# =========================

def add_to_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.user.is_authenticated:

        wishlist, created = Wishlist.objects.get_or_create(
            user=request.user
        )

        WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product
        )

    else:

        guest_wishlist = request.session.get("guest_wishlist", [])

        if product_id not in guest_wishlist:
            guest_wishlist.append(product_id)

        request.session["guest_wishlist"] = guest_wishlist

    #messages.success(request, "Product added to Wishlist ❤️")

    return redirect(request.META.get("HTTP_REFERER", "home"))


# =========================
# WISHLIST PAGE
# =========================

def wishlist(request):

    if request.user.is_authenticated:

        wishlist, created = Wishlist.objects.get_or_create(
            user=request.user
        )

        items = WishlistItem.objects.filter(
            wishlist=wishlist
        )

    else:

        guest_wishlist = request.session.get("guest_wishlist", [])

        items = Product.objects.filter(id__in=guest_wishlist)

    return render(request, "wishlist.html", {
        "items": items
    })

def remove_from_wishlist(request, product_id):

    product = get_object_or_404(Product, id=product_id)

    if request.user.is_authenticated:

        wishlist = Wishlist.objects.get(user=request.user)

        WishlistItem.objects.filter(
            wishlist=wishlist,
            product=product
        ).delete()

    else:

        guest_wishlist = request.session.get("guest_wishlist", [])

        if product_id in guest_wishlist:
            guest_wishlist.remove(product_id)

        request.session["guest_wishlist"] = guest_wishlist

    return redirect(request.META.get("HTTP_REFERER", "home"))

# ================= MY ACCOUNT =================

@login_required(login_url="login")
def my_account(request):

    orders = Order.objects.filter(
        user=request.user
    ).order_by("-id")

    address = Address.objects.filter(
        user=request.user,
        is_default=True
    ).first()

    return render(
        request,
        "account.html",
        {
            "orders": orders,
            "address": address,
        }
    )


# ================= DELETE ACCOUNT =================

@login_required(login_url="login")
def delete_account(request):

    if request.method == "POST":

        user = request.user

        logout(request)

        user.delete()

        messages.success(
            request,
            "Your account has been deleted."
        )

        return redirect("home")

    return render(
        request,
        "delete_account.html"
    )

@login_required(login_url="login")
def order_detail(request, order_id):

    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user
    )

    order_items = OrderItem.objects.filter(
        order=order
    ).select_related("product")

    return render(
        request,
        "order_detail.html",
        {
            "order": order,
            "order_items": order_items,
        }
    )