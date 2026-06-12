from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import HasInternalApiKey, IsAuthenticatedUser
from .serializers import AddToCartSerializer, InternalCreateCartSerializer
from .services import (
    add_to_cart,
    build_cart_response,
    clear_cart,
    decrease_quantity,
    get_access_token_from_request,
    get_or_create_cart,
    increase_quantity,
    remove_from_cart,
)


class CartDetailView(APIView):
    permission_classes = [IsAuthenticatedUser]

    def get(self, request):
        cart = get_or_create_cart(request.user.id)
        access_token = get_access_token_from_request(request)
        return Response(build_cart_response(cart, access_token=access_token))


class CartItemsView(APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request):
        serializer = AddToCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = get_or_create_cart(request.user.id)
        access_token = get_access_token_from_request(request)
        add_to_cart(
            cart,
            serializer.validated_data["product_id"],
            serializer.validated_data.get("quantity", 1),
            access_token=access_token,
        )
        return Response(build_cart_response(cart, access_token=access_token))

    def delete(self, request):
        cart = get_or_create_cart(request.user.id)
        clear_cart(cart)
        access_token = get_access_token_from_request(request)
        return Response(build_cart_response(cart, access_token=access_token))


class IncreaseCartItemView(APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request, pk):
        cart = get_or_create_cart(request.user.id)
        access_token = get_access_token_from_request(request)
        increase_quantity(cart, pk, access_token=access_token)
        return Response(build_cart_response(cart, access_token=access_token))


class DecreaseCartItemView(APIView):
    permission_classes = [IsAuthenticatedUser]

    def post(self, request, pk):
        cart = get_or_create_cart(request.user.id)
        access_token = get_access_token_from_request(request)
        decrease_quantity(cart, pk)
        return Response(build_cart_response(cart, access_token=access_token))


class RemoveFromCartView(APIView):
    permission_classes = [IsAuthenticatedUser]

    def delete(self, request, pk):
        cart = get_or_create_cart(request.user.id)
        access_token = get_access_token_from_request(request)
        remove_from_cart(cart, pk)
        return Response(build_cart_response(cart, access_token=access_token))


class InternalCreateCartView(APIView):
    permission_classes = [HasInternalApiKey]

    def post(self, request):
        serializer = InternalCreateCartSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        cart = get_or_create_cart(serializer.validated_data["user_id"])
        return Response(
            {
                "id": cart.id,
                "user_id": cart.user_id,
                "is_active": cart.is_active,
            },
            status=status.HTTP_200_OK,
        )
