from django.contrib import admin
from django.urls import path
from calculator.views import MaterialConsumptionView, ComputeAsyncView  # <-- импорт из приложения calculator

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/calculate-material-consumption/', MaterialConsumptionView.as_view(), name='calculate'),
    path('api/compute', ComputeAsyncView.as_view(), name='compute_async'),
]
