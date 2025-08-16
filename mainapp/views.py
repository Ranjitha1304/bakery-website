from django.shortcuts import render

def home(request):
    return render(request, 'mainapp/home.html')

def about(request):
    return render(request, 'mainapp/about.html')

def blog(request):
    return render(request, 'mainapp/blog.html')





from django.shortcuts import render, get_object_or_404
from .models import ProductCategory, Product

def products(request):
    categories = ProductCategory.objects.all().prefetch_related('products')
    return render(request, 'mainapp/products.html', {'categories': categories})






from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from .models import ProductCategory, Product, Wishlist

def category_detail(request, slug):
    category = get_object_or_404(ProductCategory, slug=slug)
    products = category.products.filter(is_active=True)

    wishlist = request.session.get('wishlist', [])
    return render(request, 'mainapp/category_detail.html', {
        'category': category,
        'products': products,
        'wishlist': wishlist
    })



def toggle_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])

    if product_id in wishlist:
        wishlist.remove(product_id)
        in_wishlist = False
    else:
        wishlist.append(product_id)
        in_wishlist = True

    request.session['wishlist'] = wishlist
    return JsonResponse({'in_wishlist': in_wishlist})


# -------------------- WISHLIST (Session-based) --------------------
def wishlist_view(request):
    wishlist_ids = request.session.get('wishlist', [])
    wishlist_items = Product.objects.filter(id__in=wishlist_ids)
    return render(request, 'mainapp/wishlist.html', {
        'wishlist_items': wishlist_items
    })

def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist = request.session.get('wishlist', [])
    if product_id not in wishlist:
        wishlist.append(product_id)
        request.session['wishlist'] = wishlist
    return JsonResponse({'success': True, 'wishlist_count': len(wishlist)})

def remove_from_wishlist(request, product_id):
    wishlist = request.session.get('wishlist', [])
    if product_id in wishlist:
        wishlist.remove(product_id)
        request.session['wishlist'] = wishlist
    return JsonResponse({'success': True, 'wishlist_count': len(wishlist)})

def remove_all_wishlist(request):
    request.session['wishlist'] = []
    return JsonResponse({'success': True, 'wishlist_count': 0})





import random
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponseBadRequest
from decimal import Decimal
from .models import ProductCategory, Product

# ------- Product Detail -------
# ------- Product Detail with Related Random Products -------
def product_detail(request, slug):
    # Main product
    product = get_object_or_404(Product, slug=slug, is_active=True)
    context = _product_detail_context(product)

    # Related products (same category, excluding current one)
    related_products = Product.objects.filter(
        category=product.category,
        is_active=True
    ).exclude(id=product.id)

    # Random selection (limit to 3)
    related_products = list(related_products)
    random.shuffle(related_products)
    related_products = related_products[:3]

    # Add wishlist info to context
    wishlist = request.session.get('wishlist', [])

    context.update({
        'related_products': related_products,
        'wishlist': wishlist
    })

    return render(request, 'mainapp/product_detail.html', context)

def product_detail_by_id(request, pk):
    product = get_object_or_404(Product, pk=pk, is_active=True)
    context = _product_detail_context(product)
    return render(request, 'mainapp/product_detail.html', context)

def _product_detail_context(product):
    # Base price is per 1 KG
    base_price = product.price or Decimal('0')
    weights = [
        {"key": "500g", "label": "500 G", "multiplier": Decimal('0.5')},
        {"key": "1kg",  "label": "1 KG",  "multiplier": Decimal('1')},
        {"key": "2kg",  "label": "2 KG",  "multiplier": Decimal('2')},
        {"key": "3kg",  "label": "3 KG",  "multiplier": Decimal('3')},
        {"key": "4kg",  "label": "4 KG",  "multiplier": Decimal('4')},
        {"key": "5kg",  "label": "5 KG",  "multiplier": Decimal('5')},
    ]
    return {
        "product": product,
        "base_price": base_price,   # price per 1 KG
        "weights": weights,
        "default_weight_key": "500g",  # default highlighted tab per your screenshot
        # Safe fallbacks if you didn’t add text fields yet
        "fallback_desc": "This delectable treat is a heavenly combination of rich, velvety chocolate and a melt-in-your-mouth texture. Whether you’re a chocolate lover or looking to satisfy your sweet tooth, this is the perfect choice.",
        "fallback_nutrition": "Serving Size (100g). Calories 323 kcal; Total Fat 15g; Saturated Fat 7g; Cholesterol 11mg; Sodium 278mg; Carbohydrates 51g; Sugar 26g; Protein 5g. *2,000 kcal diet note.*",
        "fallback_ingredients": "Chocolate Sponge, Sugar Syrup, Chocolate Cream, Chocolate Truffle.",
        "fallback_allergies": "Contains: Milk. Made in a facility that also handles Celery, Mustard, Sesame, Peanuts, Tree Nuts, Soya.",
    }







from django.shortcuts import render
from django.core.mail import send_mail
from django.conf import settings
from .forms import ContactForm

def contact(request):
    success = False
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            name = form.cleaned_data['name']
            email = form.cleaned_data['email']
            phone = form.cleaned_data['phone']
            subject = form.cleaned_data['subject']
            message = form.cleaned_data['message']

            # Combine details into email body
            email_body = f"""
            Name: {name}
            Email: {email}
            Phone: {phone}
            
            Message:
            {message}
            """

            # Send email
            send_mail(
                subject,
                email_body,
                settings.DEFAULT_FROM_EMAIL,  # From email (set in settings.py)
                [email],  # To the email entered by customer
                fail_silently=False,
            )

            success = True
            form = ContactForm()  # Clear form after sending
    else:
        form = ContactForm()

    return render(request, 'mainapp/contact.html', {'form': form, 'success': success})



from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponseBadRequest
from django.contrib import messages
from .models import Product


# ---------------- CART ADD ----------------
def cart_add(request):
    if request.method != 'POST':
        return HttpResponseBadRequest("POST required")
    try:
        product_id = int(request.POST.get('product_id'))
        weight_key = request.POST.get('weight_key')
        weight_label = request.POST.get('weight_label')
        unit_price = Decimal(request.POST.get('unit_price'))
        qty = int(request.POST.get('qty'))
    except Exception:
        return HttpResponseBadRequest("Invalid payload")

    product = get_object_or_404(Product, pk=product_id, is_active=True)
    cart = request.session.get('cart', [])

    # If same product + weight exists, increase qty
    for item in cart:
        if item["product_id"] == product_id and item["weight_key"] == weight_key:
            item["qty"] += qty
            item["subtotal"] = str(Decimal(item["unit_price"]) * item["qty"])
            break
    else:
        cart.append({
            "product_id": product.id,
            "name": product.name,
            "slug": product.slug,
            "image": product.image.url if product.image else "",
            "weight_key": weight_key,
            "weight_label": weight_label,
            "unit_price": str(unit_price),
            "qty": qty,
            "subtotal": str(unit_price * qty),
        })

    request.session.modified = True
    return JsonResponse({"ok": True, "count": len(cart)})


# ---------------- CART VIEW ----------------
def cart_view(request):
    cart = request.session.get('cart', [])
    cart_items = []
    total = Decimal("0.00")

    for item in cart:
        product = get_object_or_404(Product, id=item["product_id"])
        qty = item["qty"]
        unit_price = Decimal(item["unit_price"])
        subtotal = unit_price * qty
        total += subtotal
        cart_items.append({
            "product": product,
            "quantity": qty,
            "unit_price": unit_price,
            "subtotal": subtotal,
            "weight_label": item.get("weight_label")
        })

    return render(request, "mainapp/cart.html", {
        "cart_items": cart_items,
        "cart_total": total
    })


# ---------------- UPDATE QUANTITY ----------------
def update_cart_quantity(request, product_id):
    if request.method == 'POST':
        action = request.POST.get('action')
        cart = request.session.get('cart', [])
        
        for index, item in enumerate(cart):
            if item["product_id"] == int(product_id):
                if action == 'increase':
                    item["qty"] += 1
                elif action == 'decrease':
                    if item["qty"] > 1:
                        item["qty"] -= 1
                    else:
                        # Remove item if quantity would go below 1
                        cart.pop(index)
                        break
                
                if index < len(cart):  # Only update if item wasn't removed
                    item["subtotal"] = str(Decimal(item["unit_price"]) * item["qty"])
                break
        
        request.session.modified = True
    return redirect('cart_view')


# ---------------- REMOVE ITEM ----------------
def remove_from_cart(request, product_id):
    if request.method == 'POST':
        cart = request.session.get('cart', [])
        # Remove all instances of the product (regardless of weight)
        cart = [item for item in cart if item["product_id"] != int(product_id)]
        request.session.modified = True
    return redirect('cart_view')



# ---------------- PLACE ORDER ----------------
def place_order(request):
    if request.method == 'POST':
        request.session['cart'] = []
        messages.success(request, "Order placed successfully!")
        return redirect('order_confirmation')


# ---------------- ORDER CONFIRMATION ----------------
def order_confirmation(request):
    return render(request, 'mainapp/order_confirmation.html')



from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from django.contrib import messages
import re

def auth_page(request):
    return render(request, 'mainapp/auth_page.html')

def login_user(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        try:
            user = User.objects.get(email=email)
            username = user.username
        except User.DoesNotExist:
            messages.error(request, "Invalid email or password")
            return redirect('auth_page')

        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('home')  # Home page
        else:
            messages.error(request, "Invalid email or password")
    return redirect('auth_page')

def register_user(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        terms = request.POST.get('terms')

        # Validation
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            messages.error(request, "Enter a valid email address")
            return redirect('auth_page')
        if not first_name.isalpha() or not last_name.isalpha():
            messages.error(request, "Name should contain only letters")
            return redirect('auth_page')
        if not terms:
            messages.error(request, "You must agree to terms")
            return redirect('auth_page')

        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already registered")
            return redirect('auth_page')

        username = email.split('@')[0]
        user = User.objects.create_user(username=username, email=email,
                                        password=password,
                                        first_name=first_name,
                                        last_name=last_name)
        login(request, user)
        return redirect('index')

    return redirect('auth_page')



def cart_count(request):
    cart = request.session.get('cart', [])
    return {
        'cart_item_count': len(cart),
        'cart_items': cart  
    }