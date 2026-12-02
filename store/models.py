from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):

    CATEGORY_TYPE = [
        ('logo', 'Logo Category'),
        ('shop', 'Shop By Category'),
    ]

    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='categories/')
    category_type = models.CharField(max_length=20, choices=CATEGORY_TYPE)

    def __str__(self):
        return self.name

class Product(models.Model):

    name = models.CharField(max_length=100)
    material = models.CharField(max_length=100, blank=True)

    color = models.CharField(max_length=100, blank=True)

    brand = models.CharField(max_length=100, blank=True)

    warranty = models.CharField(max_length=100, blank=True)
    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE
    )

    price = models.DecimalField(max_digits=10, decimal_places=2)

    old_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True
    )

    image = models.ImageField(upload_to='products/')
    

    description = models.TextField()

    stock = models.PositiveIntegerField(default=10)

    featured = models.BooleanField(default=False)

    def __str__(self):
        return self.name
    
class ProductImage(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images'
    )

    image = models.ImageField(upload_to='product_gallery/')

    def __str__(self):
        return self.product.name

class Review(models.Model):

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="reviews"
    )

    name = models.CharField(max_length=100)

    rating = models.IntegerField()

    comment = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.product.name}"  


class Cart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart - {self.user.username}"


class CartItem(models.Model):
    cart = models.ForeignKey(
        Cart,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return self.product.name

    @property
    def total_price(self):
        return self.product.price * self.quantity     


    @property
    def total_old_price(self):
     if self.product.old_price:
        return self.product.old_price * self.quantity
     return 0


    @property
    def saved_amount(self):
     if self.product.old_price:
        return (self.product.old_price - self.product.price) * self.quantity
     return 0

    @property
    def discount_percent(self):
     if self.product.old_price:
        return round(
            ((self.product.old_price - self.product.price)
             / self.product.old_price) * 100
        )
     return 0

class Address(models.Model):

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    full_name = models.CharField(max_length=100)

    mobile = models.CharField(max_length=15)

    pincode = models.CharField(max_length=10)

    house = models.CharField(max_length=255)

    area = models.CharField(max_length=255)

    landmark = models.CharField(
        max_length=255,
        blank=True
    )

    city = models.CharField(max_length=100)

    state = models.CharField(max_length=100)

    is_default = models.BooleanField(default=True)

    def __str__(self):
     return f"{self.full_name} |  {self.state} ,{self.city} - {self.pincode},{self.house},{self.landmark} ,{self.mobile}"


class Order(models.Model):

    ORDER_STATUS = [
        ("Pending", "Pending"),
        ("Confirmed", "Confirmed"),
        ("Shipped", "Shipped"),
        ("Delivered", "Delivered"),
        ("Cancelled", "Cancelled"),
    ]

    PAYMENT_METHOD = [
        ("COD", "Cash On Delivery"),
        ("UPI", "UPI"),
        ("Card", "Card"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )

    address = models.ForeignKey(
        Address,
        on_delete=models.CASCADE
    )

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD,
        default="COD"
    )

    status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS,
        default="Pending"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    quantity = models.PositiveIntegerField(default=1)

    price = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    def __str__(self):
        return self.product.name  

      

class Feedback(models.Model):

    RATING_CHOICES = [

        (1, "⭐"),

        (2, "⭐⭐"),

        (3, "⭐⭐⭐"),

        (4, "⭐⭐⭐⭐"),

        (5, "⭐⭐⭐⭐⭐"),

    ]

    name = models.CharField(max_length=100)

    email = models.EmailField()

    subject = models.CharField(max_length=200)

    message = models.TextField()

    rating = models.IntegerField(choices=RATING_CHOICES)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):

        return f"{self.name} - {self.subject}"    



class Wishlist(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE
    )

    def __str__(self):
        return self.user.username


class WishlistItem(models.Model):

    wishlist = models.ForeignKey(
        Wishlist,
        on_delete=models.CASCADE
    )

    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE
    )

    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('wishlist', 'product')

    def __str__(self):
        return self.product.name    