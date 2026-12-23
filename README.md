# TileForge Studio

Aplicación web para imprimir una foto o un PDF en grande con una impresora normal. Divide la imagen en varias hojas, mejora su nitidez sin alterarla y genera un PDF con pestañas para pegarlas.

Todo ocurre en el navegador: ninguna imagen se sube a internet.

**Demo:** https://joseoe.github.io/TileForge-Studio/

## Qué hace

- Abre JPG, PNG, WebP, SVG y PDF. Se puede elegir el archivo, arrastrarlo o pegarlo con Ctrl + V.
- Propone tamaños de 1 a 12 hojas con el acomodo que mejor aprovecha el papel. También se puede definir por número de hojas o por centímetros.
- Trabaja con carta, oficio, tabloide, A4 u otra medida.
- Mejora la nitidez con IA y permite comparar el antes y el después a tamaño de impresión.
- Coloca todas las marcas donde se corta o donde la siguiente hoja las tapa. En el póster terminado no queda ninguna a la vista.
- Permite reimprimir solo las hojas que salieron mal.

## Cómo mejora la foto sin cambiarla

1. **Una sola imagen.** La IA (Real-ESRGAN general x4 v3) procesa la foto completa y las hojas se recortan después. Las zonas que se repiten entre dos hojas salen de los mismos píxeles, por eso empalman.
2. **Sin costuras internas.** La foto se procesa en parches de 188 px con 34 px de contexto por lado, que es el alcance exacto de la red.
3. **Candado de fidelidad.** El resultado se reduce al tamaño original, se compara con la foto y se corrige la diferencia. Así la IA solo aporta el detalle fino que la foto no tenía.

Hay dos modos:

| Modo | Para qué | Intensidad de IA | Respeto al detalle original |
| --- | --- | --- | --- |
| Fiel | Fotos en buen estado | 75 % | 100 % |
| Limpiar | JPG muy comprimidos (WhatsApp, capturas) | 60 % | 60 % |

La app elige el modo según la compresión del archivo y se puede cambiar.

### Qué tan fiel es

Prueba con 8 fotos: se redujeron 4 veces, se ampliaron de nuevo y se compararon con la foto real. Un PSNR o SSIM más alto significa más parecido.

| Método | PSNR | SSIM |
| --- | --- | --- |
| Ampliación normal (bicúbica) | 25.6 dB | 0.757 |
| IA sin candado (versión anterior) | 24.8 dB | 0.743 |
| Modo Fiel | 26.3 dB | 0.788 |

### Límites

- La mejora llega a 4 veces el tamaño original. Con más, la IA empieza a inventar y las caras se deforman, así que la app no lo hace y avisa.
- El resultado se limita a 40 megapíxeles en computadora y 16 en celular.
- Usa la tarjeta gráfica (WebGPU) si el navegador lo permite. Si no, usa el procesador, que tarda más.
- Los PDF no usan IA: se vuelven a dibujar a la resolución de impresión.

## Uso local

```bash
git clone https://github.com/JoseOE/TileForge-Studio.git
cd TileForge-Studio
python -m http.server 8000
# Abre http://localhost:8000
```

Conviene abrirla desde un servidor local y no con doble clic, para que encuentre el modelo en `models/`. Necesita internet para cargar jsPDF, PDF.js, ONNX Runtime y la tipografía.

## Créditos

- Creado por **José María Ortiz Escamilla**, Ingeniería en TIC.
- Modelo: [Real-ESRGAN](https://github.com/xinntao/Real-ESRGAN) de Xintao Wang et al. (BSD 3-Clause). Detalles en `models/README.md`.
