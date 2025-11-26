from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

import threading
import time 
import math
import requests


class MaterialConsumptionView(APIView):
    def post(self, request):
        data = request.data
        # Примитивный заглушечный расчет (синхронный)
        response = {
            "message": "Расчет пока не реализован (синхронный)",
            "input_data": data,
            "consumption": 0
        }
        return Response(response, status=status.HTTP_200_OK)


class ComputeAsyncView(APIView):
    """Принимает данные заказа и списка материалов, запускает фоновую задачу
    на 5-10 секунд, затем POSTит результаты на callback_url с заголовком X-Calc-Token.
    """
    def post(self, request):
        payload = request.data

        callback_url = payload.get('callback_url')
        callback_token = payload.get('callback_token')

        # собираем параметры заказа
        order_id = payload.get('order_id')
        ceiling = payload.get('ceiling_height')
        wall_thickness = payload.get('wall_thickness')
        materials = payload.get('materials', [])

        def worker():
            # имитируем задержку 5 секунд
            time.sleep(5)

            results = []
            for m in materials:
                try:
                    material_id = int(m.get('material_id'))
                except Exception:
                    continue

                wl = m.get('wall_length')
                # вычисления только при наличии всех параметров
                if wl is None or ceiling is None or wall_thickness is None:
                    # возвращаем нулевые/пустые результаты — но помечаем, что запись выполнена
                    results.append({
                        'material_id': material_id,
                        'material_consumption': 0,
                        'mortar_consumption': None,
                    })
                    continue

                try:
                    wl_f = float(wl)
                    ch_f = float(ceiling)
                    wt_f = float(wall_thickness)
                    mat_count = int(m.get('material_count', 1))
                    mat_cons_per_m3 = float(m.get('material_consumption_per_m3', 1.0))
                except Exception:
                    results.append({
                        'material_id': material_id,
                        'material_consumption': 0,
                        'mortar_consumption': None,
                    })
                    continue

                wallVolume = wl_f * ch_f * wt_f
                material_consumption = int(math.ceil(wallVolume * float(mat_count)))
                mortar_consumption = wallVolume * mat_cons_per_m3

                results.append({
                    'material_id': material_id,
                    'material_consumption': material_consumption,
                    'mortar_consumption': mortar_consumption,
                })

            # PUT результатов на callback (в задании указан PUT)
            if callback_url:
                try:
                    resp = requests.put(callback_url, json={'results': results}, headers={'X-Calc-Token': str(callback_token)}, timeout=5)
                except Exception:
                    # логируем и отказываемся молча — задание требует только отправки
                    pass

        threading.Thread(target=worker, daemon=True).start()

        # Немедленно подтверждаем приём запроса (200 OK)
        return Response({'status': 'accepted', 'order_id': order_id}, status=status.HTTP_200_OK)
