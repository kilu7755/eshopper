from django.shortcuts import render
from django.db.models import Q,Count
from .models import *
from django.shortcuts import render, get_object_or_404
from django.views.decorators.csrf import csrf_exempt

from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.paginator import Paginator
import random
from django.core.mail import send_mail
from django.conf import settings


# Helper function to get or create cart
def get_cart(request):
    if request.user.is_authenticated:
        cart, created = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, created = Cart.objects.get_or_create(session_key=session_key)
    return cart

# Cart view
def cart(request):
    categories = Category.objects.all()
    cart = get_cart(request)
    cart_items = cart.items.all()
    subtotal = cart.get_total()
    shipping = 40  # Fixed shipping cost
    discount=request.session.get("discount",0)
    total = subtotal + shipping
    total-=discount
    coupons=Coupon.objects.filter(active=True)
    
    context = {
        'cart': cart,
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'discount':discount,
        "categories": categories,
        "coupons":coupons

    }
    return render(request, "cart.html", context)

# Add to cart
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = get_cart(request)
    
    quantity = int(request.POST.get('quantity', 1))
    selected_size = request.POST.get('size', '')
    selected_color = request.POST.get('color', '')
    
    # Check if item already exists in cart
    cart_item, created = CartItem.objects.get_or_create(
        cart=cart,
        product=product,
        selected_size=selected_size,
        selected_color=selected_color,
        defaults={'quantity': quantity}
    )
    
    if not created:
        cart_item.quantity += quantity
        cart_item.save()
    
    return redirect('cart')

# Update cart item quantity
@require_POST
@csrf_exempt
def update_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    action = request.POST.get('action')
    print(f"Action received: {action}")  # Debugging line to check action value
    
    if action == 'increase':
        cart_item.quantity += 1
        print(cart_item.quantity)  # Debugging line to check quantity
        cart_item.save()
    elif action == 'decrease':
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
            cart_item.save()
        else:
            cart_item.delete()
    
    return redirect('cart')

# Remove from cart
def remove_from_cart(request, item_id):
    cart_item = get_object_or_404(CartItem, id=item_id)
    cart_item.delete()
    return redirect('cart')

def index(request):
    # Get featured/trending products (first 8)
    trending_products = Product.objects.all()[:8]
    
    # Get latest/just arrived products (last 8)
    latest_products = Product.objects.all().order_by('-id')[:8]
    
    # Get categories with product count
    categories = Category.objects.all()
    
    context = {
        'trending_products': trending_products,
        'latest_products': latest_products,
        'categories': categories,
    }
    return render(request, "index.html", context)

# def shop(request):
#     products = Product.objects.all()
#     categories = Category.objects.all()
#     sizes = Size.objects.all()
#     colors = Color.objects.all()

#     # GET selected filters
#     selected_sizes = request.GET.getlist("size")
#     selected_colors = request.GET.getlist("color")
#     selected_category = request.GET.get("category")
#     selected_prices = request.GET.getlist("price")

#     # FILTER - Category (single selection)
#     if selected_category:
#         products = products.filter(category__name=selected_category)
    
#     # FILTER - Sizes (OR logic within sizes)
#     if selected_sizes:
#         products = products.filter(sizes__name__in=selected_sizes).distinct()
    
#     # FILTER - Colors (OR logic within colors)
#     if selected_colors:
#         products = products.filter(colors__name__in=selected_colors).distinct()
    
#     # FILTER - Price (OR logic within price ranges)
#     if selected_prices:
#         price_filter = Q()
#         for p in selected_prices:
#             if not p or '-' not in p:
#                 continue
#             try:
#                 parts = p.split("-")
#                 min_price = int(parts[0])
#                 max_price = int(parts[1])
#                 price_filter |= Q(price__gte=min_price, price__lte=max_price)
#             except (ValueError, IndexError):
#                 continue
#         if price_filter:
#             products = products.filter(price_filter)

#     # Dynamic price ranges - adjust these based on your products
#     price_ranges = [
#         ("0-100", "₹0 - ₹100"),
#         ("101-200", "₹101 - ₹200"),
#         ("201-300", "₹201 - ₹300"),
#         ("301-500", "₹301 - ₹500"),
#         ("501-1000", "₹501 - ₹1000"),
#         ("1001-5000", "₹1001 - ₹5000"),
#     ]

#     context = {
#         "products": products.distinct(),
#         "categories": categories,
#         "sizes": sizes,
#         "colors": colors,
#         "price_ranges": price_ranges,
#         "selected_prices": selected_prices,
#         "selected_sizes": selected_sizes,
#         "selected_colors": selected_colors,
#         "selected_category": selected_category,
#     }

#     return render(request, "shop.html", context)
from django.db.models import Q
from .models import Product, Category, SubCategory, Size, Color

def shop(request):
    products = Product.objects.all()
    categories = Category.objects.all()
    sizes = Size.objects.all()
    colors = Color.objects.all()

    # GET filters
    selected_category = request.GET.get("category")
    selected_subcategory = request.GET.get("subcategory")
    selected_sizes = request.GET.getlist("size")
    selected_colors = request.GET.getlist("color")
    selected_prices = request.GET.getlist("price")

    # FILTER - Main Category
    if selected_category:
        products = products.filter(category__name=selected_category)
        

    # ✅ FILTER - SubCategory
    if selected_subcategory:
        products = products.filter(subcategory__name=selected_subcategory)

    # FILTER - Sizes
    if selected_sizes:
        products = products.filter(sizes__name__in=selected_sizes).distinct()

    # FILTER - Colors
    if selected_colors:
        products = products.filter(colors__name__in=selected_colors).distinct()

    # FILTER - Price
    if selected_prices:
        price_filter = Q()
        for p in selected_prices:
            if "-" in p:
                min_price, max_price = map(int, p.split("-"))
                price_filter |= Q(price__gte=min_price, price__lte=max_price)
        products = products.filter(price_filter)


    paginator = Paginator(products,6)
    page_number = request.GET.get("page",1)
    try:
        page_number = int(page_number)
    except ValueError:
        page_number = 1 
    products = paginator.get_page(page_number)
    show_page=paginator.get_elided_page_range(page_number,on_each_side=1,on_ends=1)

    price_ranges = [
        ("0-100", "₹0 - ₹100"),
        ("101-200", "₹101 - ₹200"),
        ("201-300", "₹201 - ₹300"),
        ("301-500", "₹301 - ₹500"),
        ("501-1000", "₹501 - ₹1000"),
        ("1001-5000", "₹1001 - ₹5000"),
    ]

    context = {
        "products": products,
        "categories": categories,
        "sizes": sizes,
        "colors": colors,
        "price_ranges": price_ranges,
        "selected_category": selected_category,
        "selected_subcategory": selected_subcategory,
        "selected_sizes": selected_sizes,
        "selected_colors": selected_colors,
        "selected_prices": selected_prices,
        "show_page": show_page,
    }

    return render(request, "shop.html", context)

def detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    related_products = Product.objects.filter(category=product.category).exclude(id=product_id)[:5]
    
    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, "detail.html", context)


def contact(request):
    categories = Category.objects.all()
    context = {
        
        "categories": categories,
     
     }
    return render(request, "contact.html", context)

def checkout(request):
 categories = Category.objects.all()
 context = {
        
        "categories": categories,
     
     }
 return render(request, "contact.html", context)



def register(request):
    if request.method == "POST":
        full_name = request.POST.get("full_name")
        email = request.POST.get("email")
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        # country = request.POST.get("country")
        # gender = request.POST.get("gender")
        # terms = request.POST.get("terms")

        if not full_name:
            return render(request, "register.html", {
                "error": "Full name is required"
            })
        # ✅ Password match check
        if password != confirm_password:
            return render(request, "register.html", {
                "error": "Passwords do not match"
            })

        # ✅ Username exists check
        if App_User.objects.filter(username=username).exists():
            return render(request, "register.html", {
                "error": "Username already exists"
            })

        # ✅ Email exists check
        if App_User.objects.filter(email=email).exists():
            return render(request, "register.html", {
                "error": "Email already registered"
            })

        # ✅ Terms check
        # if not terms:
        #     return render(request, "register.html", {
        #         "error": "Please accept Terms & Conditions"
        #     })

        # ✅ Save user
        user = App_User.objects.create(
            full_name=full_name,
            email=email,
            username=username,
            password=password,
            # country=country,
            # gender=gender,
            # terms_accepted=True
        )

        # ✅ Auto login (session)
        request.session["user_id"] = user.id
        request.session["username"] = user.username

        return redirect("index")

    return render(request, "register.html")

def login(request): 
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = App_User.objects.get(username=username, password=password)
            request.session["user_id"] = user.id
            request.session["username"] = user.username
            return redirect("index")
        except App_User.DoesNotExist:
            return render(request, "login.html", {
                "error": "Invalid username or password"
            })

    return render(request, "login.html")


def logout(request):
    request.session.flush()
    return redirect("index")
def profile(request):
    if not request.session.get("user_id"):
        return redirect("login")
    current_user = App_User.objects.get(id=request.session["user_id"])
    return render(request, "profile.html", {"current_user": current_user})

# def forgot_password(request):
    if request.method == "POST":
        if 'otp' in request.POST:
            # Step 2: Verify OTP and change password
            otp = request.POST.get('otp')
            new_password = request.POST.get('new_password')
            confirm_password = request.POST.get('confirm_password')
            user_id = request.session.get('reset_user_id')
            if not user_id:
                return redirect('forgot_password')
            user = App_User.objects.get(id=user_id)
            if str(user.forgot_password) == otp:
                if new_password == confirm_password:
                    user.password = new_password
                    user.forgot_password = None
                    user.save()
                    del request.session['reset_user_id']
                    return render(request, "login.html", {"msg": "Your password changed successfully. Please login."})
                else:
                    return render(request, "forgot.html", {"show_otp_form": True, "msg": "Passwords do not match"})
            else:
                return render(request, "forgot.html", {"show_otp_form": True, "msg": "Invalid OTP"})
        else:
            # Step 1: Send OTP
            identifier = request.POST.get('identifier')
            try:
                if '@' in identifier:
                    user = App_User.objects.get(email=identifier)
                    otp = random.randint(1000, 9999)
                    user.forgot_password = otp
                    user.save()
                    request.session['reset_user_id'] = user.id
                    # Send OTP via email
                    send_mail(
                        'Forgot Password OTP',
                        f'Your OTP for password reset is {otp}.',
                        'your_gmail@gmail.com',  # Replace with your sender email
                        [user.email],
                        fail_silently=False,
                    )
                    msg = "OTP sent to your email."
                else:
                    user = App_User.objects.get(phone=identifier)
                    otp = random.randint(1000, 9999)
                    user.forgot_password = otp
                    user.save()
                    request.session['reset_user_id'] = user.id
                    # For demo: print OTP to console. For production, integrate SMS API here.
                    # print(f"Send this OTP to the user's phone via SMS: {otp}")
                    # send_sms_otp(user.phone, otp)
                    msg = f"OTP sent to your phone number: {user.phone} (for demo, check console)"
                return render(request, "forgot.html", {"show_otp_form": True, "msg": msg})
            except App_User.DoesNotExist:
                return render(request, "forgot.html", {"msg": "User not found"})
    return render(request, "forgot.html")

# def otp_verify(request):
    user_id = request.session.get('reset_user_id')
    if not user_id:
        return redirect('forgot_password')
    user = App_User.objects.get(id=user_id)
    if request.method == "POST":
        otp = request.POST.get('otp')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')
        if str(user.forgot_password) == otp:
            if password == confirm_password:
                user.password = password
                user.forgot_password = None
                user.save()
                del request.session['reset_user_id']
                return redirect('login')
            else:
                return render(request, "forgot.html", {"msg": "Passwords do not match"})
        else:
            return render(request, "forgot.html", {"msg": "Invalid OTP"})
    return render(request, "login.html")

# def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        user = App_User.objects.filter(email=email).first()

        if user:
            return render(request, "forgot_password.html", {
                "success": "Email found. Contact admin to reset password."
            })
        else:
            return render(request, "forgot_password.html", {
                "error": "Email not registered"
            })

    return render(request, "forgot_password.html")


def forgot_password(request):
    if request.method == "POST":
        email = request.POST.get("email")

        user = App_User.objects.filter(email=email).first()

        if user:
            otp = random.randint(100000, 999999)
            user.forgot_password = otp
            user.save()

            request.session['reset_user_id'] = user.id

            send_mail(
                "Password Reset OTP",
                f"Your OTP is {otp}",
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )

            return redirect("otp_verify")

        else:
            return render(request, "forgot_password.html", {"msg": "Email not registered"})

    return render(request, "forgot_password.html")


def otp_verify(request):
    user_id = request.session.get('reset_user_id')

    if not user_id:
        return redirect('forgot_password')

    user = App_User.objects.get(id=user_id)

    if request.method == "POST":
        otp = request.POST.get('otp')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        if str(user.forgot_password) == str(otp):

            if password == confirm_password:

                user.password = password
                user.forgot_password = None
                user.save()

                del request.session['reset_user_id']

                return redirect('login')

            else:
                return render(request, "otp_verify.html", {"msg": "Passwords do not match"})

        else:
            return render(request, "otp_verify.html", {"msg": "Invalid OTP"})

    return render(request, "otp_verify.html")

# def search(request):
    query = request.GET.get('q')
    products = Product.objects.all()

    if query:
        words = query.lower().split()  # ['men', 'shirt']

        for word in words:
            products = products.filter(
                 Q(category__name__iexact=word) |   # exact match for category
                Q(subcategory__name__iexact=word) |  # exact match for subcategory
                Q(name__icontains=word)  # partial match only for name
            )

    return render(request, 'search_results.html', {
        'products': products,
        'query': query
    })


# def search(request):
    query = request.GET.get('q')
    products = Product.objects.none()

    if query:
        words = query.lower().split()

        products = Product.objects.all()

        for word in words:
            products = products.filter(
                Q(category__name__iexact=word) |   # exact match for category
                Q(subcategory__name__iexact=word) |  # exact match for subcategory
                Q(name__icontains=word)  # partial match only for name
            )

    return render(request, 'search_results.html', {
        'products': products,
        'query': query
    })
def search(request):
    query = request.GET.get('q')
    products = Product.objects.none()

    if query:
        products = Product.objects.filter(
            name__iexact=query   # exact full match
        )

    return render(request, 'search_results.html', {
        'products': products,
        'query': query
    })


def toggle_wishlist(request, product_id):
    """Add/remove a product from the logged-in AppUser's wishlist."""
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    try:
        app_user = App_User.objects.get(id=user_id)
    except App_User.DoesNotExist:
        request.session.pop("user_id", None)
        request.session.pop("user_name", None)
        return redirect("login")

    product = get_object_or_404(Product, id=product_id)
    wishlist, _ = Wishlist.objects.get_or_create(user=app_user)
    existing = WishlistItem.objects.filter(wishlist=wishlist, product=product)
    if existing.exists():
        existing.delete()
    else:
        WishlistItem.objects.create(wishlist=wishlist, product=product)

    # Go back where we came from, or to wishlist page
    return redirect(request.META.get("HTTP_REFERER") or "wishlist")


def wishlist(request):
    """Show all wishlisted items for the logged-in AppUser."""
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")
    try:
        app_user = App_User.objects.get(id=user_id)
    except App_User.DoesNotExist:
        request.session.pop("user_id", None)
        request.session.pop("user_name", None)
        return redirect("login")

    # contacts = Contact.objects.first()
    categories = Category.objects.annotate(count=Count("product"))
    wishlist_obj = Wishlist.objects.filter(user=app_user).first()
    if wishlist_obj:
        items = wishlist_obj.items.select_related("product")
    else:
        items = []

    wishlist_ids, wishlist_count = _wishlist_ids_and_count(request)

    return render(request, "wishlist.html", {
        "categories": categories,
        "user_name": request.session.get("user_name") or app_user.full_name,
        "wishlist_items": items,
        "wishlist_ids": wishlist_ids,
        "wishlist_count": wishlist_count,
    })

def _wishlist_ids_and_count(request):
    """Return (product_id_list, count) for the logged-in AppUser's wishlist."""
    user_id = request.session.get("user_id")
    if not user_id:
        return [], 0
    try:
        app_user = App_User.objects.get(id=user_id)
    except App_User.DoesNotExist:
        return [], 0
    wishlist = Wishlist.objects.filter(user=app_user).first()
    if not wishlist:
        return [], 0
    ids = list(
        wishlist.items.values_list("product_id", flat=True)
    )
    return ids, len(ids)

def apply_coupon(request):

    if request.method == "POST":
        code = request.POST.get("coupon_code")

        try:
            coupon = Coupon.objects.get(name__iexact=code, active=True)

            # store coupon in session
            request.session["coupon_id"] = coupon.id
            request.session["discount"] = coupon.price_off

        except Coupon.DoesNotExist:
            request.session["coupon_id"] = None
            request.session["discount"] = 0

    return redirect("cart")

from django.shortcuts import render, redirect
# from .forms import OrderForm  
import razorpay # type: ignore
from django.conf import settings
from .models import Order

def checkout(request):
    cart = get_cart(request)
    cart_items = cart.items.all()

    subtotal = cart.get_total()
    shipping = 40
    total = subtotal + shipping

    # Razorpay order create
    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

    print("KEY:", settings.RAZORPAY_KEY_ID)
    print("SECRET:", settings.RAZORPAY_KEY_SECRET)

    payment = client.order.create({
        "amount": int(total * 100),  # paise
        "currency": "INR",
        "payment_capture": 1
    })

    if request.method == "POST":
        Order.objects.create(
            first_name=request.POST.get('first_name'),
            last_name=request.POST.get('last_name'),
            email=request.POST.get('email'),
            mobile_no=request.POST.get('mobile_no'),
            address_line1=request.POST.get('address_line1'),
            address_line2=request.POST.get('address_line2'),
            country=request.POST.get('country'),
            state=request.POST.get('state'),
            city=request.POST.get('city'),
            zip_code=request.POST.get('zip_code'),
            subtotal=subtotal,
            shipping=shipping,
            total=total,
            payment_method="Razorpay"
        )

        # clear cart after order
        cart.items.all().delete()

        return redirect('index')

    context = {
        'cart_items': cart_items,
        'subtotal': subtotal,
        'shipping': shipping,
        'total': total,
        'payment': payment,
        'razorpay_key': settings.RAZORPAY_KEY_ID
    }

    return render(request, "checkout.html", context)