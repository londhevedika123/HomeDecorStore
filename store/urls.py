from django.urls import path
from . import views

urlpatterns = [

    path('', views.home, name='home'),

    path('category/<str:category_name>/', views.category_page, name='category_page'),

    path('product/', views.product, name='product'),

    path('product/<int:id>/', views.product_details, name='product_details'),

    path('register/', views.register, name='register'),

    path('login/', views.login_user, name='login'),

    path('logout/', views.logout_user, name='logout'),

   path(
    "add-to-cart/<int:product_id>/",
    views.add_to_cart,
    name="add_to_cart"
   ),

   path(
    "cart/",
    views.cart,
    name="cart"
    ),

path(
    "increase/<int:product_id>/",
    views.increase_quantity,
    name="increase_quantity",
),

path(
    "decrease/<int:product_id>/",
    views.decrease_quantity,
    name="decrease_quantity",
),

path(
    "remove/<int:product_id>/",
    views.remove_cart_item,
    name="remove_cart_item",
),
   

path(
    "checkout/",
    views.checkout,
    name="checkout",
),

path(
    "buy-now/<int:product_id>/",
    views.buy_now,
    name="buy_now",
),

path(
    "add-address/",
    views.add_address,
    name="add_address",
),  

path(
    "update-address/<int:address_id>/",
    views.update_address,
    name="update_address",
),

path(
    "place-order/",
    views.place_order,
    name="place_order",
),

path(
    "order-success/<int:order_id>/",
    views.order_success,
    name="order_success",
),



path(
    "search/",
    views.search_products,
    name="search_products",
),
path(
    "search-suggestions/",
    views.search_suggestions,
    name="search_suggestions",
),


path(
    "feedback/",
    views.feedback,
    name="feedback",
),

path(
    "add-to-wishlist/<int:product_id>/",
    views.add_to_wishlist,
    name="add_to_wishlist"
),

path(
    "wishlist/",
    views.wishlist,
    name="wishlist"
),

path(
    "remove-from-wishlist/<int:product_id>/",
    views.remove_from_wishlist,
    name="remove_from_wishlist"
),

path(
    "account/",
    views.my_account,
    name="my_account",
),

path(
    "delete-account/",
    views.delete_account,
   
    name="delete_account",
),
path(
    "order/<int:order_id>/",
    views.order_detail,
    name="order_detail"
),

]