from django.contrib import admin
from .models import *

admin.site.register(Product)
admin.site.register(Category)
admin.site.register(SubCategory)
admin.site.register(Size)
admin.site.register(Color)
admin.site.register(ProductImage)
admin.site.register(ProductInformation)
admin.site.register(Review)
admin.site.register(App_User)
admin.site.register(Wishlist)
admin.site.register(WishlistItem)
admin.site.register(Coupon)
admin.site.register(Order)

