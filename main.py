"""
App de Reconocimiento Facial para Android
Permite seleccionar imagen de la galería y enviarla al servidor
"""

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.image import Image as KivyImage
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.clock import Clock
from kivy.utils import platform
import requests
import os
import io
from PIL import Image as PILImage
import threading

# ============================================
# CONFIGURACIÓN - CAMBIA ESTO POR TU URL DE SERVEO
# ============================================
SERVIDOR_URL = "https://05c1c5eb9672fcf1-181-208-180-19.serveousercontent.com"
# ============================================

# Importaciones específicas para Android
if platform == 'android':
    from android.permissions import request_permissions, Permission
    from android import activity
    from jnius import autoclass
    PythonActivity = autoclass('org.kivy.android.PythonActivity')
    Intent = autoclass('android.content.Intent')

class LoadingPopup(Popup):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Procesando'
        self.size_hint = (0.7, 0.3)
        self.auto_dismiss = False
        content = BoxLayout(orientation='vertical', padding=10)
        content.add_widget(Label(text='Enviando imagen al servidor...'))
        content.add_widget(ProgressBar(max=100, value=50))
        self.content = content

class ResultCard(BoxLayout):
    def __init__(self, rostro_data, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint_y = None
        self.height = 80
        self.padding = 10
        
        nombre_label = Label(
            text=f"{rostro_data['nombre']}",
            font_size='18sp',
            color=(0, 1, 0, 1) if rostro_data['coincide'] else (1, 0, 0, 1),
            bold=True
        )
        self.add_widget(nombre_label)
        
        if rostro_data.get('confianza'):
            confianza = Label(
                text=f"Confianza: {rostro_data['confianza']*100:.1f}%",
                font_size='14sp'
            )
            self.add_widget(confianza)

class FaceRecognitionApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 15
        self.spacing = 15
        self.selected_image_data = None
        
        # Encabezado
        self.add_widget(Label(
            text='Reconocimiento Facial',
            font_size='24sp',
            size_hint_y=0.1,
            bold=True
        ))
        
        # Preview de imagen
        self.preview = KivyImage(
            size_hint_y=0.4,
            allow_stretch=True,
            keep_ratio=True
        )
        self.add_widget(self.preview)
        
        # Botones
        buttons = BoxLayout(size_hint_y=0.15, spacing=10)
        self.btn_select = Button(text='📁 SELECCIONAR IMAGEN')
        self.btn_select.bind(on_press=self.seleccionar_imagen)
        buttons.add_widget(self.btn_select)
        
        self.btn_compare = Button(text='🔍 COMPARAR', disabled=True)
        self.btn_compare.bind(on_press=self.comparar_imagen)
        buttons.add_widget(self.btn_compare)
        self.add_widget(buttons)
        
        # Estado
        self.status = Label(
            text='Listo. Selecciona una imagen.',
            size_hint_y=0.1,
            color=(1, 1, 0, 1)
        )
        self.add_widget(self.status)
        
        # Resultados
        self.result_scroll = ScrollView(size_hint_y=0.25)
        self.result_layout = GridLayout(cols=1, spacing=10, size_hint_y=None)
        self.result_layout.bind(minimum_height=self.result_layout.setter('height'))
        self.result_scroll.add_widget(self.result_layout)
        self.add_widget(self.result_scroll)
        
        # Verificar conexión
        Clock.schedule_once(self.verificar_conexion, 1)
        
        if platform == 'android':
            self.pedir_permisos()
    
    def pedir_permisos(self):
        try:
            request_permissions([Permission.READ_EXTERNAL_STORAGE, Permission.INTERNET])
        except:
            pass
    
    def verificar_conexion(self, dt):
        threading.Thread(target=self._verificar_conexion).start()
    
    def _verificar_conexion(self):
        try:
            response = requests.get(f"{SERVIDOR_URL}/health", timeout=5)
            if response.status_code == 200:
                data = response.json()
                Clock.schedule_once(lambda dt: self._mostrar_estado(
                    f"✅ Conectado - {data['faces_loaded']} personas", "verde"
                ))
            else:
                Clock.schedule_once(lambda dt: self._mostrar_estado(
                    "⚠️ Servidor con error", "amarillo"
                ))
        except:
            Clock.schedule_once(lambda dt: self._mostrar_estado(
                "❌ Servidor no disponible", "rojo"
            ))
    
    def _mostrar_estado(self, texto, color):
        colores = {"verde": (0,1,0,1), "rojo": (1,0,0,1), "amarillo": (1,1,0,1)}
        self.status.text = texto
        self.status.color = colores.get(color, (1,1,0,1))
    
    def seleccionar_imagen(self, instance):
        if platform == 'android':
            self._seleccionar_android()
    
    def _seleccionar_android(self):
        try:
            intent = Intent(Intent.ACTION_GET_CONTENT)
            intent.setType("image/*")
            current_activity = PythonActivity.mActivity
            current_activity.startActivityForResult(
                Intent.createChooser(intent, 'Selecciona una imagen'), 100
            )
            activity.bind(on_activity_result=self._on_imagen_seleccionada)
        except Exception as e:
            self._mostrar_estado(f"Error: {str(e)[:30]}", "rojo")
    
    def _on_imagen_seleccionada(self, request_code, result_code, intent):
        if request_code == 100 and result_code == -1:
            try:
                uri = intent.getData()
                content_resolver = PythonActivity.mActivity.getContentResolver()
                input_stream = content_resolver.openInputStream(uri)
                self.selected_image_data = input_stream.read()
                input_stream.close()
                
                # Mostrar preview
                pil_image = PILImage.open(io.BytesIO(self.selected_image_data))
                pil_image.thumbnail((400, 400))
                temp_file = '/sdcard/temp_preview.jpg'
                pil_image.save(temp_file)
                self.preview.source = temp_file
                self.preview.reload()
                
                self.btn_compare.disabled = False
                self._mostrar_estado("✅ Imagen cargada. Presiona COMPARAR", "verde")
            except Exception as e:
                self._mostrar_estado(f"Error: {str(e)[:30]}", "rojo")
    
    def comparar_imagen(self, instance):
        if not self.selected_image_data:
            return
        
        self.btn_compare.disabled = True
        self.btn_select.disabled = True
        self.loading = LoadingPopup()
        self.loading.open()
        self.result_layout.clear_widgets()
        threading.Thread(target=self._enviar_al_servidor).start()
    
    def _enviar_al_servidor(self):
        try:
            files = {'image': ('foto.jpg', self.selected_image_data, 'image/jpeg')}
            response = requests.post(f"{SERVIDOR_URL}/recognize", files=files, timeout=30)
            Clock.schedule_once(lambda dt: self.loading.dismiss())
            
            if response.status_code == 200:
                data = response.json()
                Clock.schedule_once(lambda dt: self._mostrar_resultados(data))
            else:
                Clock.schedule_once(lambda dt: self._mostrar_estado(
                    f"Error {response.status_code}", "rojo"
                ))
        except Exception as e:
            Clock.schedule_once(lambda dt: self.loading.dismiss())
            Clock.schedule_once(lambda dt: self._mostrar_estado(
                f"Error: {str(e)[:30]}", "rojo"
            ))
        finally:
            Clock.schedule_once(lambda dt: self._reactivar_botones())
    
    def _mostrar_resultados(self, data):
        if data.get('success') and data.get('faces_detected', 0) > 0:
            self._mostrar_estado(f"✅ {data['faces_detected']} rostro(s) detectado(s)", "verde")
            for rostro in data['results']:
                self.result_layout.add_widget(ResultCard(rostro))
        else:
            self._mostrar_estado("❌ No se detectaron rostros", "rojo")
    
    def _reactivar_botones(self):
        self.btn_compare.disabled = False
        self.btn_select.disabled = False

class FaceRecognitionAppMain(App):
    def build(self):
        return FaceRecognitionApp()

if __name__ == '__main__':
    FaceRecognitionAppMain().run()
