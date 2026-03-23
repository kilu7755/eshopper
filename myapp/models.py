from django.db import models
from django.utils import timezone
from django.contrib.auth.models import User

class Category(models.Model):

    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name
    
class SubCategory(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name="subcategories", null=True,
    blank=True)
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name



class Size(models.Model):

    name = models.CharField(max_length=10)

    def __str__(self):
        return self.name



class Color(models.Model):

    name = models.CharField(max_length=20)

    def __str__(self):
        return self.name



class Product(models.Model):

    name = models.CharField(max_length=200)

    price = models.DecimalField(max_digits=10, decimal_places=2)

    description = models.TextField()

    image = models.ImageField(upload_to='products/')

    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    subcategory = models.ForeignKey(SubCategory, on_delete=models.CASCADE,null=True,
    blank=True)

    sizes = models.ManyToManyField(Size, blank=True)

    colors = models.ManyToManyField(Color, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return self.name



# for carousel multiple images
class ProductImage(models.Model):

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')

    image = models.ImageField(upload_to='products/')


    def __str__(self):
        return self.product.name



# Additional Information tab list items
class ProductInformation(models.Model):

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='information')

    text = models.CharField(max_length=255)

    def __str__(self):
        return self.text



# Reviews tab
class Review(models.Model):

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='reviews')

    name = models.CharField(max_length=100)

    email = models.EmailField()

    comment = models.TextField()

    rating = models.IntegerField()

    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.name


class Cart(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, null=True, blank=True)
    session_key = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Cart {self.id}"
    
    def get_total(self):
        return sum(item.get_total() for item in self.items.all())
    
    def get_item_count(self):
        return sum(item.quantity for item in self.items.all())

class CartItem(models.Model):
    cart = models.ForeignKey(Cart, related_name='items', on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    selected_size = models.CharField(max_length=50, null=True, blank=True)
    selected_color = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
    
    def get_total(self):
        return self.product.price * self.quantity
    
class App_User(models.Model):

    # GENDER_CHOICES = (
    #     ('Female', 'Female'),
    #     ('Male', 'Male'),
    #     ('Other', 'Other'),
    # )

    full_name = models.CharField(max_length=150)
    username = models.CharField(max_length=100, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)
    forgot_password = models.CharField(max_length=6, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.username


class Wishlist(models.Model):
    user = models.ForeignKey(App_User, on_delete=models.CASCADE, related_name="wishlists",null=True)
    created_at = models.DateTimeField(auto_now_add=True,null=True)

    def __str__(self):
        return f"Wishlist of {self.user.username}"


class WishlistItem(models.Model):
    wishlist = models.ForeignKey(Wishlist, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("wishlist", "product")

    def __str__(self):
        return f"{self.wishlist.user.username} - {self.product.name}"
    
class Coupon(models.Model):
    user=models.ForeignKey(App_User,on_delete=models.CASCADE, null=True, blank=True)
    name=models.CharField(max_length=30,null=True)
    eligible=models.TextField(null=True)
    price_off=models.PositiveIntegerField(null=True)
    active=models.BooleanField(null=True)

    def __str__(self):
        return str(self.name)


from django.db import models
class Order(models.Model):
    first_name = models.CharField(max_length=100,blank=True, null=True)
    last_name = models.CharField(max_length=100,blank=True, null=True)
    email = models.EmailField()
    mobile_no = models.CharField(max_length=15,blank=True, null=True)
    address_line1 = models.CharField(max_length=255, blank=True, null=True)
    address_line2 = models.CharField(max_length=255, blank=True, null=True)
    country = models.CharField(max_length=100,blank=True, null=True)
    state = models.CharField(max_length=100,blank=True, null=True)
    city = models.CharField(max_length=100,blank=True, null=True)
    zip_code = models.CharField(max_length=20, blank=True, null=True)
    product_name = models.CharField(max_length=255, blank=True, null=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    shipping = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    payment_method = models.CharField(max_length=50,blank=True, null=True)

    def _str_(self):
        return f"Order by {self.first_name} {self.last_name}"