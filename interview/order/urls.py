
from django.urls import path
from interview.order.views import (
    DeactivateOrderView,
    ListOrdersInDateRangeAPIView,
    OrderListCreateView,
    OrderTagListCreateView,
    OrderTagsAPIView,
    TagOrdersAPIView,
)


urlpatterns = [
    path('tags/', OrderTagListCreateView.as_view(), name='order-tags-list'),
    path('tags/<int:tag_id>/orders/', TagOrdersAPIView.as_view(), name='tag-orders'),
    path('', OrderListCreateView.as_view(), name='order-list'),
    path('<int:order_id>/deactivate/', DeactivateOrderView.as_view(), name='deactivate-order'),
    path('date-range/', ListOrdersInDateRangeAPIView.as_view(), name='orders-date-range'),
    path('<int:order_id>/tags/', OrderTagsAPIView.as_view(), name='order-tags'),
]
