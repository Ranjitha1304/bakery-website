from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),  # root URL
    path('about/', views.about, name='about'),
    path('blog/', views.blog, name='blog'),
    path('contact/', views.contact, name='contact'),


    path('products/', views.products, name='products'),

    path('category/<slug:slug>/', views.category_detail, name='category_detail'),



     # Product detail (use slug; fallback id route also added)
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('product/<int:pk>/', views.product_detail_by_id, name='product_detail_by_id'),

    path('wishlist/', views.wishlist_view, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('wishlist/remove_all/', views.remove_all_wishlist, name='remove_all_wishlist'),

    # New toggle URL for category detail hearts
    path('wishlist/toggle/<int:product_id>/', views.toggle_wishlist, name='toggle_wishlist'),

    # Cart URLs
    path('cart/', views.cart_view, name='cart_view'),
    path('cart/add/', views.cart_add, name='cart_add'),
    path('cart/update/<int:product_id>/', views.update_cart_quantity, name='update_cart_quantity'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),

    path("place-order/", views.place_order, name="place_order"),

    path('auth/', views.auth_page, name='auth_page'),
    path('login/', views.login_user, name='login_user'),
    path('register/', views.register_user, name='register_user'),

    path('order-confirmation/', views.order_confirmation, name='order_confirmation'),
]
