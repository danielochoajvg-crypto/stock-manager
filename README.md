# Stock Manager — Gestión de ventas y stock mayorista

Trabajo integrador de Python Intermedio · Tecno 3F

Aplicación local de escritorio para administrar productos, clientes y ventas. Está basada en el proyecto de inventario proporcionado por el profesor durante la cursada (ZIP de referencia, commit `b0f85bf`). Conserva su arquitectura MVC, sus cuatro tablas, los módulos del frontend y sus operaciones originales. La adaptación principal consiste en implementar las dos búsquedas exigidas por la pauta desafío y garantizar la integridad del stock.

## Requisitos

- Linux Mint (o un sistema compatible con Python y Tkinter).
- Python 3.10 o superior, pip y soporte para entornos virtuales.
- Tkinter del sistema y las dependencias de `requirements.txt`.
- Conexión a Internet para instalar las dependencias la primera vez.

## Instalación y ejecución

### 1. Obtener el proyecto

Clonar el repositorio de GitHub:

```bash
git clone https://github.com/danielochoajvg-crypto/stock-manager.git
cd stock-manager
```

Si se dispone del ZIP, descomprimirlo en una carpeta nueva y entrar a `stock-manager` en lugar de clonar. Todos los comandos siguientes deben ejecutarse en esa carpeta, donde se encuentran `main.py` y `run_gui.py`.

### 2. Instalar los componentes del sistema en Linux Mint

Si todavía no están instalados:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-pip python3-tk
```

Verificar Python:

```bash
python3 --version
```

### 3. Crear y activar el entorno virtual

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 4. Instalar las librerías

```bash
python -m pip install -r requirements.txt
```

Las dependencias son FastAPI, Uvicorn, Pydantic, Requests y CustomTkinter. SQLite3 forma parte de Python. No se necesita instalar un servidor de bases de datos ni PyInstaller.

### 5. Iniciar el backend (terminal 1)

```bash
python main.py
```

Dejar esta terminal abierta. Uvicorn escuchará en `127.0.0.1:8000`. La base `inventory.db` se creará automáticamente en el directorio del proyecto si no existe.

Abrir en el navegador: <http://127.0.0.1:8000/docs> (Swagger UI). También se puede consultar <http://127.0.0.1:8000/products/> para verificar la conexión.

### 6. Iniciar el frontend (terminal 2)

Abrir otra terminal en la misma carpeta:

```bash
source .venv/bin/activate
python run_gui.py
```

La ventana de Stock Manager se abrirá en modo oscuro. Para cerrar el sistema, cerrar la ventana y detener el backend con `Ctrl+C`.

## Uso

- **Productos:** crear productos con nombre, precio mayorista por unidad y stock; consultar, editar o eliminar productos sin ventas asociadas. El stock se expresa en unidades enteras de la presentación comercial elegida.
- **Clientes:** registrar nombre, correo obligatorio y único, y teléfono opcional; consultar y eliminar clientes sin ventas asociadas.
- **Ventas:** escribir el correo exacto del cliente y presionar Buscar o Enter. El cliente queda identificado por su ID, nombre y estado de selección. Buscar un producto por parte de su nombre. Si existe una sola coincidencia se selecciona automáticamente; si hay varias, elegir una de la lista. Se muestran ID, precio y stock antes de habilitar la cantidad. Agregar cantidades al carrito y confirmar. El backend vuelve a validar stock y calcula los importes con los precios vigentes al confirmar. El historial conserva los precios efectivamente vendidos.

El carrito es temporal: el stock no se descuenta hasta confirmar. Si se repite un producto, sus cantidades se acumulan. El botón **Vaciar carrito** permite corregir una selección antes de confirmar. Si se cambia de pantalla, el historial se refresca y se invalidan las selecciones de búsqueda; el carrito permanece hasta confirmar o vaciarlo.

No se incluyen proveedores, facturación, pagos, autenticación, categorías, edición de clientes ni edición/anulación de ventas, por estar fuera del alcance de la consigna y del ejemplo de referencia.

## API REST

| Método | Ruta | Operación |
|---|---|---|
| GET | `/products/` | Listar productos |
| GET | `/products/search?name=arroz` | Buscar coincidencias parciales |
| GET | `/products/{product_id}` | Consultar producto |
| POST | `/products/` | Crear producto |
| PUT | `/products/{product_id}` | Modificar producto |
| DELETE | `/products/{product_id}` | Eliminar producto |
| GET | `/customers/` | Listar clientes |
| GET | `/customers/search?email=cliente@ejemplo.com` | Buscar cliente exacto |
| POST | `/customers/` | Crear cliente |
| DELETE | `/customers/{customer_id}` | Eliminar cliente |
| GET | `/sales/` | Consultar ventas con sus detalles |
| POST | `/sales/` | Registrar venta y descontar stock |

Los endpoints usan JSON y consultas SQL con parámetros `?`. FastAPI valida los datos con Pydantic. Las respuestas incluyen 200, 201, 400, 404 y 422 según corresponda.

## Arquitectura

```text
stock-manager/
├── app/
│   ├── controllers/        # Controlador de productos
│   ├── models/             # SQL y transacción de venta
│   ├── routes/             # Endpoints y manejo de errores HTTP
│   ├── views/              # Schemas Pydantic
│   └── database.py        # Conexión e inicialización SQLite
├── frontend/
│   ├── components/        # Sidebar, tarjetas y formularios
│   ├── services/          # Solicitudes HTTP con requests
│   ├── views/             # Pantallas de productos, clientes y ventas
│   ├── api_service.py     # Archivo de referencia original conservado
│   ├── app.py             # Ventana principal y navegación
│   └── config.py          # URL de productos y configuración visual
├── main.py                # Backend
├── run_gui.py             # Frontend
├── launcher.py            # Lanzador opcional del profesor
├── requirements.txt
├── README.md
└── .gitignore
```

Se conserva el patrón explicado en clase: las rutas de productos delegan en `ProductController`, mientras que las rutas sencillas de clientes y ventas llaman a sus modelos. Las vistas del backend son schemas; las del frontend son pantallas. El frontend nunca accede directamente a SQLite.

La base contiene cuatro tablas relacionadas: `customers`, `products`, `sales` y `sale_details`. Las claves foráneas se habilitan en cada conexión y las filas se recuperan mediante `sqlite3.Row`. La venta utiliza una transacción con commit y rollback, que guarda cabecera y detalle y descuenta stock como una sola operación.

## Prueba rápida del desafío

1. Crear un cliente con correo `compras@ejemplo.com`.
2. Crear `Arroz fino` (precio 1000, stock 10), `Arroz integral` (precio 1500, stock 8) y `Aceite` (precio 2000, stock 0).
3. En Ventas, buscar el correo del cliente. Debe mostrarse su identificación.
4. Buscar `arroz`: deben aparecer dos resultados. Elegir Arroz fino, agregar 3 unidades.
5. Buscar `integral`: debe seleccionarse automáticamente. Agregar 2 unidades.
6. El carrito debe mostrar $6.000,00. Confirmar y comprobar el historial. Los stocks deben quedar en 7 y 6 unidades, respectivamente.
7. Buscar `aceite`: debe aparecer stock cero y no permitir agregar. Buscar un nombre inexistente y comprobar el aviso.
8. Intentar vender una cantidad mayor al stock y comprobar que no se registra la venta.

## Base de datos y entrega

La base se genera vacía: no se incluyen los registros de ejemplo del profesor ni datos personales. No copiar una base antigua del proyecto original: `CREATE TABLE IF NOT EXISTS` no modifica las tablas ya existentes. Si se hizo una prueba con el esquema anterior, conservar una copia de seguridad y utilizar una carpeta limpia para iniciar esta versión. No borrar una base que tenga información que se necesite conservar.

La base local, los entornos virtuales, cachés y archivos de empaquetado están excluidos por `.gitignore`. Publicar únicamente el código, la documentación y los archivos de configuración necesarios. El ejecutable independiente no forma parte de la entrega obligatoria.

## Referencia académica

Proyecto de ejemplo de gestión de inventario del docente de Python Intermedio, Tecno 3F; material de la cursada, consigna del trabajo integrador y aclaraciones de la clase 11. Se reutiliza como base conforme a la autorización de uso académico expresada en la clase.
