from django.urls import path, register_converter

from . import views
from .converters import UnicodeSlugConverter

register_converter(UnicodeSlugConverter, 'uslug')

urlpatterns = [
    path('', views.ArticleListView.as_view(), name='article_list'),
    path('article/new/', views.ArticleCreateView.as_view(), name='article_create'),
    path('article/<uslug:slug>/', views.ArticleDetailView.as_view(), name='article_detail'),
    path('article/<uslug:slug>/edit/', views.ArticleUpdateView.as_view(), name='article_update'),
    path('article/<uslug:slug>/delete/', views.ArticleDeleteView.as_view(), name='article_delete'),
    path('article/<uslug:slug>/comment/', views.add_comment, name='add_comment'),
    path('article/<uslug:slug>/like/', views.toggle_like, name='toggle_like'),
    path('signup/', views.signup, name='signup'),
]
