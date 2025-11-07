from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.core.window import Window
from kivy.config import Config
import cmath
import re

Config.set('graphics', 'resizable', False)  
Config.set('graphics', 'fullscreen', 'auto') 

class ContenedorPrincipal(BoxLayout):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

       
        self._keyboard = Window.request_keyboard(self._keyboard_closed, self)
        if self._keyboard:
            self._keyboard.bind(on_key_down=self.teclado_presionado)

    def _keyboard_closed(self):
        if self._keyboard:
            self._keyboard.unbind(on_key_down=self.teclado_presionado)
            self._keyboard = None

    

    def agregar(self, valor):
        """Agrega texto donde esté el cursor."""
        display = self.ids.display

        if display.text == "Error":
            display.text = ""
            display.cursor = (0, 0)

        pos = display.cursor_index()
        texto = display.text
        display.text = texto[:pos] + str(valor) + texto[pos:]
        display.cursor = (pos + len(valor), 0)

    def limpiar(self):
        self.ids.display.text = ""

    def borrar_ultimo(self):
        display = self.ids.display
        if display.text == "Error":
            display.text = ""
        else:
            pos = display.cursor_index()
            if pos > 0:
                texto = display.text
                display.text = texto[:pos-1] + texto[pos:]
                display.cursor = (pos-1, 0)

    def calcular(self):
        expr = self.ids.display.text
        try:
            expr = expr.replace("i", "j")  
            expr = expr.replace("^", "**") 
            expr = expr.replace("%", "/100")  

          
            def reemplazar_raiz(match):
                num = match.group(1)
                return f"(complex({num})**0.5)"
            expr = re.sub(r"√\((.*?)\)", reemplazar_raiz, expr)

            
            resultado = eval(expr, {"__builtins__": None},
                             {"complex": complex, "j": 1j, "cmath": cmath})

          
            def limpiar_numero(num):
                if isinstance(num, complex):
                    real = 0 if abs(num.real) < 1e-10 else round(num.real, 10)
                    imag = 0 if abs(num.imag) < 1e-10 else round(num.imag, 10)
                    if real == 0 and imag != 0:
                        return f"{imag}i" 
                    elif imag == 0:
                        return str(real)
                    else:
                        signo = "+" if imag >= 0 else "-"
                        return f"({real}{signo}{abs(imag)}i)"
                elif isinstance(num, float):
                    return str(round(num, 10))
                return str(num)

            self.ids.display.text = limpiar_numero(resultado)

        except Exception:
            self.ids.display.text = "Error"



    def teclado_presionado(self, keyboard, keycode, text, modifiers):
        key, key_str = keycode

        if text:
            if text in "0123456789.+-*/()^":
                self.agregar(text)
            elif text.lower() == "i":
                self.agregar("i")
            elif text == "%":
                self.agregar("%")
            elif text == "√":
                self.agregar("√(")

        if key in (13, 40):  
            self.calcular()
        elif key == 8:  
            self.borrar_ultimo()

        return True


class MyApp(App):
    def build(self):
        return ContenedorPrincipal()


if __name__ == "__main__":
    MyApp().run()
