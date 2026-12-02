from django.contrib import admin
from .models import Category, Product, ProductImage, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'category_type')
    search_fields = ('name',)

# Inline images inside Product page
class ProductImageInline(admin.TabularInline):
    model = ProductImage
    extra = 4   # Shows 4 empty image upload boxes    

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'category',
        'price',
        'stock',
        'featured'
    )

    list_filter = (
        'category',
        'featured'
    )

    search_fields = (
        'name',
    )
    inlines = [ProductImageInline]

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):

    list_display = (
        'product',
        'name',
        'rating',
        'created_at',
    )

    list_filter = (
        'rating',
        'product',
    )

    search_fields = (
        'name',
        'comment',
    ) 
from .models import Cart, CartItem
admin.site.register(Cart)
admin.site.register(CartItem)

from .models import (
    Category,
    Product,
    ProductImage,
    Review,
    Cart,
    CartItem,
    Address,
    Order,
    OrderItem,
)

admin.site.register(Address)
admin.site.register(Order)
admin.site.register(OrderItem)


from django.contrib import admin
from .models import Feedback

admin.site.register(Feedback)

from .models import Wishlist, WishlistItem

admin.site.register(Wishlist)
admin.site.register(WishlistItem)

