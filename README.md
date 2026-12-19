# 🧩 TileForge Studio — Motor de Ampliación en Mosaico & Posterización

Aplicación web Open Source para dividir, reescalar e imprimir imágenes (`PNG`, `JPG`, `SVG`) y documentos `PDF` a través de múltiples hojas físicas (Carta, A4, Oficio, Tabloide) con pestañas de pegado milimétricas y sin pérdida de calidad.

## ✨ Características Principales
- **Soporte Nativo de Imágenes y PDFs:** Rasterización vectorial de alta resolución mediante `PDF.js`.
- **Geometría Exacta de Impresión:** Cálculo en tiempo real de márgenes de impresora, pestañas de traslape (*overlap*) y marcas de corte.
- **Semáforo de Nitidez (DPI) y Filtros:** Modos Suavizado Bicúbico, Pixel Art (*Nearest Neighbor*) y Póster Semitono (*Halftone*).
- **✨ Redefinición de nitidez con IA:** Real-ESRGAN corre en tu navegador (WebGPU, o CPU si no hay GPU) y reconstruye los detalles de imágenes borrosas o pequeñas antes de dividirlas en hojas.
- **Resolución de impresión configurable:** PDF a 150, 200 o 300 DPI.
- **Impresión Selectiva Anti-Atascos:** Activa o desactiva hojas individuales haciendo clic directamente en el lienzo interactivo.
- **100% Client-Side:** Procesamiento local en el navegador con `HTML5 Canvas`, `jsPDF` y `ONNX Runtime Web`. Tus imágenes nunca se suben a ningún servidor.

## 🧠 Cómo funciona la mejora con IA
1. TileForge calcula cuántos DPI rinde tu imagen en el tamaño de póster elegido y cuánto hay que ampliarla para llegar a la resolución de impresión (por ejemplo 200 DPI).
2. La IA (Real-ESRGAN general x4 v3) procesa **la imagen completa** en parches con 24 px de contexto extra, y el resultado se ensambla sin costuras.
3. Las hojas se recortan después de esa única imagen mejorada, con la misma geometría en milímetros de siempre. Por eso **las hojas siguen empalmando exactamente igual**: ninguna hoja se procesa por separado y la proporción de la imagen no cambia.
4. Con el control de **Intensidad** puedes mezclar la versión de IA con el original si quieres un resultado más fiel, y con la lupa *Antes / Con IA* ves la diferencia a tamaño de impresión.

En PDFs no se usa IA: como son vectoriales, TileForge los vuelve a dibujar directamente a la resolución de impresión.

## 🚀 Uso Local
La IA descarga su modelo (`models/realesr-general-x4v3.onnx`, ≈5 MB) la primera vez. Para que lo encuentre en tu carpeta, abre la app desde un servidor local en lugar de hacer doble clic en el archivo:

```bash
git clone https://github.com/JoseOE/TileForge-Studio.git
cd TileForge-Studio
python -m http.server 8000
# Abre http://localhost:8000
```

Si abres `index.html` directamente (`file://`), la app intenta descargar el modelo desde jsDelivr, que lo sirve desde este repositorio en GitHub.

## 👨‍💻 Autor
Desarrollado por **José María Ortiz Escamilla** (Ing. en TICs • Full-Stack & Web Tools)
- Repositorio: [JoseOE/TileForge-Studio](https://github.com/JoseOE/TileForge-Studio)

## 📄 Créditos
- Modelo de IA: [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) de Xintao Wang et al. (BSD 3-Clause). Detalles en `models/README.md`.
