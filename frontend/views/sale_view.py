import customtkinter as ctk
from tkinter import messagebox, StringVar
from frontend.services.sale_service import SaleService
from frontend.services.customer_service import CustomerService
from frontend.services.product_service import ProductService
from frontend.config import COLORS

class SaleView(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)
        self.grid_rowconfigure(0, weight=1)

        self.cart_items = []
        self.selected_customer = None
        self.selected_product = None

        # Columna Izquierda: Generar Venta
        self.checkout_frame = ctk.CTkScrollableFrame(self, corner_radius=10, width=340)
        self.checkout_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

        ctk.CTkLabel(self.checkout_frame, text="Nueva Venta", font=ctk.CTkFont(size=18, weight="bold")).pack(padx=20, pady=(20, 15))

        # Desafío A: búsqueda exacta y fijado del cliente.
        ctk.CTkLabel(self.checkout_frame, text="Correo del cliente").pack(anchor="w", padx=15)
        self.customer_query = StringVar(master=self, value="")
        customer_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        customer_frame.pack(fill="x", padx=15, pady=3)
        self.txt_customer = ctk.CTkEntry(customer_frame, textvariable=self.customer_query)
        self.txt_customer.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkButton(customer_frame, text="Buscar", width=65, command=self.search_customer).pack(side="right")
        self.txt_customer.bind("<Return>", self.search_customer)
        self.lbl_customer = ctk.CTkLabel(self.checkout_frame, text="Sin cliente seleccionado", wraplength=285, justify="left")
        self.lbl_customer.pack(fill="x", padx=15, pady=(0, 6))

        # Desafío B: búsqueda parcial, listado y selección de productos.
        ctk.CTkLabel(self.checkout_frame, text="Nombre del producto").pack(anchor="w", padx=15)
        self.product_query = StringVar(master=self, value="")
        product_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        product_frame.pack(fill="x", padx=15, pady=3)
        self.txt_product = ctk.CTkEntry(product_frame, textvariable=self.product_query)
        self.txt_product.pack(side="left", fill="x", expand=True, padx=(0, 5))
        ctk.CTkButton(product_frame, text="Buscar", width=65, command=self.search_products).pack(side="right")
        self.txt_product.bind("<Return>", self.search_products)
        self.results_frame = ctk.CTkFrame(self.checkout_frame, fg_color="transparent")
        self.results_frame.pack(fill="x", padx=15)
        self.lbl_product = ctk.CTkLabel(self.checkout_frame, text="Sin producto seleccionado", wraplength=285, justify="left")
        self.lbl_product.pack(fill="x", padx=15, pady=(0, 6))

        self.txt_qty = ctk.CTkEntry(self.checkout_frame, placeholder_text="Cantidad", state="disabled")
        self.txt_qty.pack(padx=20, pady=4, fill="x")

        self.btn_add = ctk.CTkButton(self.checkout_frame, text="Agregar al Carrito", command=self.add_to_cart, fg_color=COLORS["info"], state="disabled")
        self.btn_add.pack(padx=20, pady=4, fill="x")
        self.customer_query.trace_add("write", self.clear_customer_selection)
        self.product_query.trace_add("write", self.clear_product_selection)

        self.cart_box = ctk.CTkTextbox(self.checkout_frame, height=90, state="disabled")
        self.cart_box.pack(padx=20, pady=8, fill="x")

        ctk.CTkButton(self.checkout_frame, text="Vaciar carrito", command=self.clear_cart, fg_color=COLORS["cancel"]).pack(padx=20, pady=2, fill="x")

        self.lbl_total = ctk.CTkLabel(self.checkout_frame, text="Total: $0.00", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_total.pack(padx=20, pady=8)

        btn_process = ctk.CTkButton(self.checkout_frame, text="Confirmar Venta", command=self.process_sale, fg_color=COLORS["success"])
        btn_process.pack(padx=20, pady=(5, 15), fill="x")

        # Columna Derecha: Historial y Detalles
        self.history_frame = ctk.CTkFrame(self, corner_radius=10)
        self.history_frame.grid(row=0, column=1, padx=(0, 15), pady=15, sticky="nsew")

        ctk.CTkLabel(self.history_frame, text="Registro de Ventas", font=ctk.CTkFont(size=20, weight="bold")).pack(anchor="w", padx=15, pady=15)
        self.scroll = ctk.CTkScrollableFrame(self.history_frame)
        self.scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))

        self.load_sales_history()

    def clear_customer_selection(self, *args):
        self.selected_customer = None
        self.lbl_customer.configure(text="Sin cliente seleccionado", text_color=("gray10", "gray90"))

    def clear_product_selection(self, *args):
        self.selected_product = None
        for widget in self.results_frame.winfo_children():
            widget.destroy()
        self.lbl_product.configure(text="Sin producto seleccionado", text_color=("gray10", "gray90"))
        self.txt_qty.configure(state="normal")
        self.txt_qty.delete(0, "end")
        self.txt_qty.configure(state="disabled")
        self.btn_add.configure(state="disabled")

    def search_customer(self, event=None):
        self.clear_customer_selection()
        email = self.customer_query.get().strip()
        if not email:
            self.lbl_customer.configure(text="Ingrese el correo del cliente", text_color=COLORS["status_err"])
            return
        customer, err = CustomerService.search_by_email(email)
        if err or not customer:
            self.lbl_customer.configure(text=err or "Cliente no encontrado", text_color=COLORS["status_err"])
            return
        self.selected_customer = customer
        self.lbl_customer.configure(text=f"✓ Cliente #{customer['id']} - {customer['name']}\nEstado: seleccionado", text_color=COLORS["status_ok"])

    def search_products(self, event=None):
        self.clear_product_selection()
        name = self.product_query.get().strip()
        if not name:
            self.lbl_product.configure(text="Ingrese un nombre de producto", text_color=COLORS["status_err"])
            return
        products, err = ProductService.search_by_name(name)
        if err or not products:
            self.lbl_product.configure(text=err or "No se encontraron productos", text_color=COLORS["status_err"])
            return
        if len(products) == 1:
            self.select_product(products[0])
        else:
            self.lbl_product.configure(text="Seleccione una coincidencia")
            for product in products:
                text = f"#{product['id']} {product['name']} | Stock: {product['stock']}"
                ctk.CTkButton(self.results_frame, text=text, anchor="w",
                              command=lambda p=product: self.select_product(p)).pack(fill="x", pady=2)

    def select_product(self, product):
        self.clear_product_selection()
        self.selected_product = product
        # El stock mostrado por la API todavía no descuenta el carrito local.
        reserved = sum(i["quantity"] for i in self.cart_items if i["product_id"] == product["id"])
        available = max(0, product["stock"] - reserved)
        self.lbl_product.configure(
            text=f"#{product['id']} - {product['name']}\nPrecio: ${product['price']:.2f} | Stock: {product['stock']}\nDisponible para agregar: {available}",
            text_color=COLORS["status_ok"] if available else COLORS["status_err"])
        if available:
            self.txt_qty.configure(state="normal")
            self.btn_add.configure(state="normal")

    def add_to_cart(self):
        prod_info = self.selected_product
        try:
            qty = int(self.txt_qty.get().strip())
        except ValueError:
            qty = 0
        if not prod_info or qty <= 0:
            messagebox.showwarning("Atención", "Seleccioná un producto y una cantidad entera positiva")
            return
        reserved = sum(i["quantity"] for i in self.cart_items if i["product_id"] == prod_info["id"])
        if qty + reserved > prod_info["stock"]:
            messagebox.showwarning("Atención", "Stock insuficiente para esa cantidad")
            return
        # Unificar las líneas repetidas del mismo producto.
        for item in self.cart_items:
            if item["product_id"] == prod_info["id"]:
                item["quantity"] += qty
                item["price"] = prod_info["price"]
                item["name"] = prod_info["name"]
                item["subtotal"] = round(item["price"] * item["quantity"], 2)
                break
        else:
            subtotal = round(prod_info["price"] * qty, 2)
            self.cart_items.append({"product_id": prod_info["id"], "name": prod_info["name"], "quantity": qty, "price": prod_info["price"], "subtotal": subtotal})
        self.update_cart_display()
        self.select_product(prod_info)

    def clear_cart(self):
        self.cart_items.clear()
        self.update_cart_display()
        self.clear_product_selection()

    def update_cart_display(self):
        self.cart_box.configure(state="normal")
        self.cart_box.delete("1.0", "end")
        total = 0.0
        for item in self.cart_items:
            self.cart_box.insert("end", f"{item['name']} x{item['quantity']} = ${item['subtotal']:.2f}\n")
            total += item["subtotal"]
        self.cart_box.configure(state="disabled")
        self.lbl_total.configure(text=f"Total: ${total:.2f}")

    def process_sale(self):
        if self.selected_customer is None or not self.cart_items:
            messagebox.showwarning("Atención", "Debe seleccionar un cliente y tener productos en el carrito")
            return

        customer_id = self.selected_customer["id"]
        items_payload = [{"product_id": i["product_id"], "quantity": i["quantity"]} for i in self.cart_items]

        ok, err = SaleService.create_sale(customer_id, items_payload)
        if not ok:
            messagebox.showerror("Error", str(err))
            self.clear_product_selection()
            return

        messagebox.showinfo("Éxito", "Venta procesada con éxito")
        self.cart_items.clear()
        self.update_cart_display()
        self.customer_query.set("")
        self.product_query.set("")
        self.load_sales_history()

    def load_sales_history(self):
        for w in self.scroll.winfo_children():
            w.destroy()

        sales, err = SaleService.get_all()
        if err:
            ctk.CTkLabel(self.scroll, text=str(err), text_color=COLORS["status_err"], wraplength=300).pack(pady=10)
            return
        if not sales:
            ctk.CTkLabel(self.scroll, text="No hay ventas registradas").pack(pady=10)
            return

        for s in sales:
            card = ctk.CTkFrame(self.scroll, corner_radius=8, fg_color=COLORS["bg_card"])
            card.pack(fill="x", padx=5, pady=5)

            ctk.CTkLabel(card, text=f"Venta #{s['id']} | Cliente: {s['customer_name']} | Fecha: {s['date']} | Total: ${s['total']:.2f}", font=ctk.CTkFont(size=13, weight="bold"), wraplength=390, justify="left").pack(anchor="w", padx=10, pady=(8, 4))

            details_text = " | ".join([f"{item['product_name']} (x{item['quantity']} a ${item['unit_price']:.2f})" for item in s["items"]])
            ctk.CTkLabel(card, text=f"Detalle: {details_text}", text_color=COLORS["muted_text"], font=ctk.CTkFont(size=12), wraplength=390, justify="left").pack(anchor="w", padx=10, pady=(0, 8))

    def refresh(self):
        """Actualiza todos los datos de la vista al enfocarla."""
        self.clear_customer_selection()
        self.clear_product_selection()
        self.load_sales_history()