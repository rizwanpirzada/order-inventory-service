
from django.urls import path
from interview.order.views import (
    DeactivateOrderView,
    ListOrdersInDateRangeAPIView,
    OrderListCreateView,
    OrderTagListCreateView,
    OrderTagsAPIView,
)


urlpatterns = [
    path('tags/', OrderTagListCreateView.as_view(), name='order-tags-list'),
    path('', OrderListCreateView.as_view(), name='order-list'),
    path('<int:order_id>/deactivate/', DeactivateOrderView.as_view(), name='deactivate-order'),
    path('date-range/', ListOrdersInDateRangeAPIView.as_view(), name='orders-date-range'),
    path('<int:order_id>/tags/', OrderTagsAPIView.as_view(), name='order-tags'),
]
