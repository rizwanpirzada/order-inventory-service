from datetime import datetime

from django.shortcuts import get_object_or_404
from django.http import JsonResponse
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from interview.order.models import Order, OrderTag
from interview.order.serializers import OrderSerializer, OrderTagSerializer


class OrderListCreateView(generics.ListCreateAPIView):
    queryset = Order.objects.all()
    serializer_class = OrderSerializer


class OrderTagListCreateView(generics.ListCreateAPIView):
    queryset = OrderTag.objects.all()
    serializer_class = OrderTagSerializer


class DeactivateOrderView(APIView):
    def post(self, request, *args, **kwargs):
        order_id = kwargs.get('order_id')
        if not order_id:
            return JsonResponse({'error': 'Missing order ID'}, status=400)

        order = get_object_or_404(Order, pk=order_id)
        order.is_active = False
        order.save()

        return JsonResponse({'message': 'Order deactivated successfully'})


class ListOrdersInDateRangeAPIView(APIView):

    def get(self, request, format=None):
        start_date = request.query_params.get('start_date')
        embargo_date = request.query_params.get('embargo_date')

        if not start_date or not embargo_date:
            return Response(
                {'error': 'Both start_date and embargo_date are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            embargo_date = datetime.strptime(embargo_date, '%Y-%m-%d').date()
        except ValueError:
            return Response(
                {'error': 'Invalid date format. Use YYYY-MM-DD.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        orders = Order.objects.filter(
            start_date__gte=start_date,
            embargo_date__lte=embargo_date,
        )
        orders_data = [
            {
                'id': order.id,
                'inventory': order.inventory.name,
                'start_date': order.start_date,
                'embargo_date': order.embargo_date,
            }
            for order in orders
        ]
        return Response({'orders': orders_data})


class OrderTagsAPIView(APIView):

    def get(self, request, order_id, format=None):
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            return Response({'error': 'Order not found.'}, status=status.HTTP_404_NOT_FOUND)

        tags = order.tags.all()
        serializer = OrderTagSerializer(tags, many=True)
        return Response({'tags': serializer.data})


class TagOrdersAPIView(APIView):

    def get(self, request, tag_id, format=None):
        try:
            tag = OrderTag.objects.get(id=tag_id)
        except OrderTag.DoesNotExist:
            return Response({'error': 'Tag not found.'}, status=status.HTTP_404_NOT_FOUND)

        orders = tag.orders.all()
        serializer = OrderSerializer(orders, many=True)
        return Response({'orders': serializer.data})
