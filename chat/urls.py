from django.urls import path
from .views import ChatView
#urlpatterns = [
    #path('', ChatView.as_view(), name='chat'),
#]


urlpatterns = [
    path('',        ChatView.as_view(),              name='chat'),
   # path('reset/',  ChatHistoryDeleteView.as_view(),  name='chat-reset'),
]