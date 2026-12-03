import random
import tkinter as tk
from tkinter import messagebox, ttk
from storage import StorageManager


class SacethyxApp:
    """Kelas Utama Antarmuka Grafis (GUI) Sistem Pemantauan SACETHYX"""
    def __init__(self, root):
        self.root = root
        self.root.title("SACETHYX - Sistem Pengelolaan Buah Pascapanen & Filtrasi Etilen")
        self.root.geometry("980x680")
        self.root.minsize(920, 620)
        self.root.configure(bg="#f0f4f8")

        # Inisialisasi Pengelola Data & Penyimpanan
        self.manager = StorageManager()
        self.is_logged_in = False
        self.current_user = ""
        self.current_role = ""

        # Styling ttk modern
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background="#f0f4f8", borderwidth=0)
        style.configure("TNotebook.Tab", font=("Segoe UI", 10, "bold"), padding=[14, 6])
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#e1e8ed")
        style.configure("Treeview", font=("Segoe UI", 10), rowheight=28)

        self.show_login_screen()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # =========================================================================
    # 1. HALAMAN LOGIN
    # =========================================================================
    def show_login_screen(self):
        self.clear_window()
        self.is_logged_in = False
        self.current_user = ""
        self.current_role = ""

        login_frame = tk.Frame(
            self.root, bg="white", bd=1, relief="solid", padx=45, pady=40
        )
        login_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            login_frame, text="SACETHYX", font=("Segoe UI", 24, "bold"),
            fg="#1e6f50", bg="white"
        ).pack(pady=(0, 5))

        tk.Label(
            login_frame,
            text="Sistem Kontrol Atmosfer Termodifikasi & Kartrid Karbon Aktif",
            font=("Segoe UI", 10), fg="#555555", bg="white"
        ).pack(pady=(0, 25))

        tk.Label(
            login_frame, text="Nama Pengguna (Username):",
            font=("Segoe UI", 10, "bold"), bg="white"
        ).pack(anchor="w")
        self.entry_user = tk.Entry(login_frame, font=("Segoe UI", 11), width=32, bd=2, relief="groove")
        self.entry_user.pack(pady=(4, 15))
        self.entry_user.focus()

        tk.Label(
            login_frame, text="Kata Sandi (Password):",
            font=("Segoe UI", 10, "bold"), bg="white"
        ).pack(anchor="w")
        self.entry_pass = tk.Entry(login_frame, font=("Segoe UI", 11), width=32, show="•", bd=2, relief="groove")
        self.entry_pass.pack(pady=(4, 24))

        btn_login = tk.Button(
            login_frame, text="MASUK KE DASBOR", font=("Segoe UI", 11, "bold"),
            bg="#1e6f50", fg="white", width=28, pady=7, relief="flat", cursor="hand2",
            command=self.handle_login
        )
        btn_login.pack()

        self.root.bind("<Return>", lambda event: self.handle_login())

    def handle_login(self):
        username = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not username or not password:
            messagebox.showwarning(
                "Input Kosong",
                "Nama pengguna dan kata sandi wajib diisi!"
            )
            return

        user = self.manager.authenticate(username, password)
        if user:
            self.root.unbind("<Return>")
            self.is_logged_in = True
            self.current_user = user.get_username()
            self.current_role = user.get_role()
            self.manager.push_log(
                f"Pengguna '{self.current_user}' ({self.current_role}) berhasil masuk ke sistem."
            )
            self.show_dashboard()
        else:
            messagebox.showerror(
                "Akses Ditolak",
                "Nama pengguna atau kata sandi salah!\nSilakan periksa kembali kredensial Anda."
            )

    # =========================================================================
    # 2. DASBOR UTAMA
    # =========================================================================
    def show_dashboard(self):
        self.clear_window()

        header = tk.Frame(self.root, bg="#1e6f50", height=62)
        header.pack(fill="x")

        tk.Label(
            header, text="  SACETHYX  |  Dasbor Pemantauan & Manajemen Pascapanen",
            font=("Segoe UI", 14, "bold"), fg="white", bg="#1e6f50"
        ).pack(side="left", padx=15, pady=15)

        tk.Button(
            header, text="Keluar (Logout)", font=("Segoe UI", 9, "bold"),
            bg="#d9534f", fg="white", padx=12, pady=4, relief="flat", cursor="hand2",
            command=self.logout
        ).pack(side="right", padx=20, pady=15)

        tk.Label(
            header, text=f"{self.current_role}: {self.current_user}",
            font=("Segoe UI", 10), fg="#e0f2f1", bg="#1e6f50"
        ).pack(side="right", padx=10)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=18, pady=15)

        self.tab_monitor = tk.Frame(self.notebook, bg="white")
        self.tab_inventory = tk.Frame(self.notebook, bg="white")
        self.tab_logs = tk.Frame(self.notebook, bg="white")

        self.notebook.add(self.tab_monitor, text="  1. Pemantauan Mikroklimat & Kartrid  ")
        self.notebook.add(self.tab_inventory, text="  2. Manajemen Stok Buah  ")
        self.notebook.add(self.tab_logs, text="  3. Riwayat Aktivitas & Info  ")

        self.build_monitor_tab()
        self.build_inventory_tab()
        self.build_logs_tab()

        self.refresh_all_views()
        self.update_sensor_simulation()

    def logout(self):
        self.manager.push_log(f"Pengguna '{self.current_user}' keluar dari sistem.")
        self.show_login_screen()

    # =========================================================================
    # TAB 1: PEMANTAUAN MIKROKLIMAT & KARTRID KARBON AKTIF
    # =========================================================================
    def build_monitor_tab(self):
        tk.Label(
            self.tab_monitor,
            text="Kondisi Ruang Penyimpanan Atmosfer Termodifikasi (Real-Time)",
            font=("Segoe UI", 13, "bold"), fg="#1e6f50", bg="white"
        ).pack(pady=(20, 15))

        cards_frame = tk.Frame(self.tab_monitor, bg="white")
        cards_frame.pack(pady=10, padx=20, fill="x")
        for i in range(4):
            cards_frame.columnconfigure(i, weight=1, uniform="sensor_card")

        self.lbl_temp_val = self.create_sensor_card(
            cards_frame, 0, "Suhu Ruangan", "12.4 °C", "#0275d8", "Target Ideal: 10°C - 15°C"
        )
        self.lbl_hum_val = self.create_sensor_card(
            cards_frame, 1, "Kelembapan (RH)", "88.5 %", "#5bc0de", "Target Ideal: 85% - 92%"
        )
        self.lbl_eth_val = self.create_sensor_card(
            cards_frame, 2, "Kadar Gas Etilen", f"{self.manager.ethylene_val} ppm", "#f0ad4e", "Ambang Batas: < 3.0 ppm"
        )
        self.lbl_cart_val = self.create_sensor_card(
            cards_frame, 3, "Kesehatan Kartrid", f"{self.manager.cartridge_health} %", "#2e7d32", "Media: Karbon Ampas Tebu"
        )

        self.lbl_system_status = tk.Label(
            self.tab_monitor,
            text="STATUS SISTEM: NORMAL - Penyaringan Gas Etilen Optimal",
            font=("Segoe UI", 11, "bold"), fg="#2e7d32", bg="#e8f5e9", pady=12, relief="groove"
        )
        self.lbl_system_status.pack(fill="x", padx=25, pady=22)

        ctrl_frame = tk.LabelFrame(
            self.tab_monitor, text=" Kontrol Simulasi & Pemeliharaan Perangkat ",
            font=("Segoe UI", 10, "bold"), bg="white", padx=20, pady=18
        )
        ctrl_frame.pack(fill="x", padx=25, pady=5)

        tk.Button(
            ctrl_frame, text="Simulasi Lonjakan Gas Etilen",
            font=("Segoe UI", 10, "bold"), bg="#f0ad4e", fg="white", padx=16, pady=7,
            relief="flat", cursor="hand2", command=self.simulate_ethylene_spike
        ).pack(side="left", padx=(0, 15))

        tk.Button(
            ctrl_frame, text="Ganti Kartrid Karbon Aktif Baru",
            font=("Segoe UI", 10, "bold"), bg="#1e6f50", fg="white", padx=16, pady=7,
            relief="flat", cursor="hand2", command=self.replace_cartridge
        ).pack(side="left")

    def create_sensor_card(self, parent, col, title, initial_val, color, subtitle):
        card = tk.Frame(parent, bg="#f8fafc", bd=1, relief="solid", padx=15, pady=20)
        card.grid(row=0, column=col, padx=8, sticky="nsew")

        tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), fg="#444444", bg="#f8fafc").pack()
        lbl_val = tk.Label(card, text=initial_val, font=("Segoe UI", 20, "bold"), fg=color, bg="#f8fafc")
        lbl_val.pack(pady=10)
        tk.Label(card, text=subtitle, font=("Segoe UI", 8), fg="#777777", bg="#f8fafc").pack()
        return lbl_val

    def simulate_ethylene_spike(self):
        self.manager.ethylene_val = 4.85
        self.manager.cartridge_health = max(15, self.manager.cartridge_health - 25)
        self.manager.push_log(
            f"SIMULASI: Lonjakan gas etilen terdeteksi ({self.manager.ethylene_val} ppm)! "
            f"Kapasitas kartrid tersisa {self.manager.cartridge_health}%."
        )
        self.refresh_all_views()

    def replace_cartridge(self):
        self.manager.cartridge_health = 100
        self.manager.push_log("PEMELIHARAAN: Kartrid karbon aktif ampas tebu telah diganti baru (100%).")
        messagebox.showinfo(
            "Penggantian Kartrid Berhasil",
            "Kartrid karbon aktif ampas tebu telah diperbarui ke kapasitas 100%."
        )
        self.refresh_all_views()

    def update_sensor_simulation(self):
        if not self.is_logged_in:
            return

        temp = round(random.uniform(11.8, 13.5), 1)
        humidity = round(random.uniform(86.0, 91.5), 1)

        if self.manager.cartridge_health > 15 and self.manager.ethylene_val > 1.0:
            self.manager.ethylene_val = round(self.manager.ethylene_val - 0.25, 2)
        else:
            self.manager.ethylene_val = round(self.manager.ethylene_val + random.uniform(-0.05, 0.12), 2)

        self.lbl_temp_val.config(text=f"{temp} °C")
        self.lbl_hum_val.config(text=f"{humidity} %")
        self.lbl_eth_val.config(text=f"{self.manager.ethylene_val} ppm")
        self.lbl_cart_val.config(text=f"{self.manager.cartridge_health} %")

        if self.manager.ethylene_val >= 3.0 and self.manager.cartridge_health <= 15:
            self.lbl_system_status.config(
                text="STATUS SISTEM: KRITIS - Kadar Etilen Tinggi & Kartrid Jenuh Total (15%)!",
                fg="#d9534f"
            )
        elif self.manager.ethylene_val >= 3.0:
            self.lbl_system_status.config(
                text="STATUS SISTEM: PERINGATAN - Kadar Gas Etilen Tinggi (Proses Filtrasi Aktif)",
                fg="#d9534f"
            )
        elif self.manager.cartridge_health <= 25:
            self.lbl_system_status.config(
                text="STATUS SISTEM: PERHATIAN - Kapasitas Kartrid Menipis <= 25% (Segera Ganti Kartrid)",
                fg="#f0ad4e"
            )
        else:
            self.lbl_system_status.config(
                text="STATUS SISTEM: NORMAL - Penyaringan Gas Etilen Optimal",
                fg="#2e7d32"
            )

        self.root.after(2500, self.update_sensor_simulation)

    # =========================================================================
    # TAB 2: MANAJEMEN STOK BUAH (ANTREAN FIFO)
    # =========================================================================
    def build_inventory_tab(self):
        is_operator = ("Operator" in self.current_role)

        if is_operator:
            # --- Bagian Atas: Formulir Tambah Buah (Hanya Operator) ---
            form_add = tk.LabelFrame(
                self.tab_inventory, text=" Tambah Stok Buah Masuk ke Ruang Penyimpanan (Maks. 10 Ton) ",
                font=("Segoe UI", 10, "bold"), bg="white", padx=15, pady=12
            )
            form_add.pack(fill="x", padx=20, pady=(15, 10))

            tk.Label(form_add, text="Pilih Jenis Buah:", font=("Segoe UI", 10), bg="white").grid(row=0, column=0, padx=5, sticky="w")
            fruit_names = self.manager.get_fruit_list()
            self.combo_fruit_in = ttk.Combobox(
                form_add, values=fruit_names, state="readonly", width=22, font=("Segoe UI", 10)
            )
            self.combo_fruit_in.grid(row=0, column=1, padx=5)
            if fruit_names:
                self.combo_fruit_in.current(0)
            self.combo_fruit_in.bind("<<ComboboxSelected>>", self.on_fruit_selected)

            self.lbl_auto_type = tk.Label(
                form_add, text="", font=("Segoe UI", 9, "bold"), fg="#1e6f50", bg="#e8f5e9", padx=10, pady=3
            )
            self.lbl_auto_type.grid(row=0, column=2, padx=10)
            self.on_fruit_selected()

            tk.Label(form_add, text="Jumlah (kg):", font=("Segoe UI", 10), bg="white").grid(row=0, column=3, padx=5)
            self.entry_qty_in = tk.Entry(form_add, width=10, font=("Segoe UI", 10), bd=2, relief="groove")
            self.entry_qty_in.grid(row=0, column=4, padx=5)

            self.btn_add_stock = tk.Button(
                form_add, text="+ Simpan ke Antrean", font=("Segoe UI", 10, "bold"),
                bg="#1e6f50", fg="white", padx=14, pady=4, relief="flat", cursor="hand2",
                command=self.handle_add_fruit,
                state=tk.NORMAL if fruit_names else tk.DISABLED
            )
            self.btn_add_stock.grid(row=0, column=5, padx=10)

            # --- Bagian Kelola Jenis Buah (Hanya Operator) ---
            catalog_frame = tk.LabelFrame(
                self.tab_inventory, text=" Kelola Jenis Buah ",
                font=("Segoe UI", 10, "bold"), bg="white", padx=12, pady=8
            )
            catalog_frame.pack(fill="x", padx=20, pady=(0, 8))

            tk.Label(
                catalog_frame, text="Jenis baru:", font=("Segoe UI", 9), bg="white"
            ).grid(row=0, column=0, padx=4, pady=4, sticky="w")
            self.entry_new_fruit = tk.Entry(catalog_frame, width=20, font=("Segoe UI", 9))
            self.entry_new_fruit.grid(row=0, column=1, padx=4, pady=4)
            tk.Label(
                catalog_frame, text="Klasifikasi:", font=("Segoe UI", 9), bg="white"
            ).grid(row=0, column=2, padx=4, pady=4)
            self.combo_new_fruit_type = ttk.Combobox(
                catalog_frame, values=("Klimakterik", "Non-Klimakterik"),
                state="readonly", width=19, font=("Segoe UI", 9)
            )
            self.combo_new_fruit_type.current(0)
            self.combo_new_fruit_type.grid(row=0, column=3, padx=4, pady=4)
            tk.Button(
                catalog_frame, text="Tambah Jenis", font=("Segoe UI", 9, "bold"),
                bg="#1e6f50", fg="white", padx=10, pady=3, relief="flat",
                cursor="hand2", command=self.handle_add_fruit_type
            ).grid(row=0, column=4, padx=8, pady=4)

            tk.Label(
                catalog_frame, text="Hapus dari daftar:", font=("Segoe UI", 9), bg="white"
            ).grid(row=1, column=0, padx=4, pady=4, sticky="w")
            self.combo_delete_fruit = ttk.Combobox(
                catalog_frame, values=fruit_names,
                state="readonly", width=19, font=("Segoe UI", 9)
            )
            self.combo_delete_fruit.grid(row=1, column=1, padx=4, pady=4)
            if fruit_names:
                self.combo_delete_fruit.current(0)
            tk.Button(
                catalog_frame, text="Hapus Jenis", font=("Segoe UI", 9, "bold"),
                bg="#d9534f", fg="white", padx=10, pady=3, relief="flat",
                cursor="hand2", command=self.handle_delete_fruit_type
            ).grid(row=1, column=4, padx=8, pady=4)
            tk.Label(
                catalog_frame, text="Stok yang sudah tercatat tidak ikut dihapus.",
                font=("Segoe UI", 8, "italic"), fg="#666666", bg="white"
            ).grid(row=1, column=2, columnspan=2, padx=4, pady=4, sticky="w")
        else:
            # --- Banner Mode Read-Only untuk Admin ---
            tk.Label(
                self.tab_inventory,
                text="Mode Pemantauan (Read-Only): Anda masuk sebagai Admin dan hanya dapat melihat data stok buah.",
                font=("Segoe UI", 10, "bold"), fg="#0275d8", bg="#e8f4fd", pady=10, relief="groove"
            ).pack(fill="x", padx=20, pady=(15, 10))

        # --- Indikator Kapasitas Terpakai (Tampil untuk Admin & Operator) ---
        self.lbl_capacity_info = tk.Label(
            self.tab_inventory,
            text="Kapasitas Ruang Penyimpanan: 0 / 10,000 kg (0.0%)",
            font=("Segoe UI", 9, "bold"), fg="#1e6f50", bg="#f0fdf4", pady=5, relief="solid", bd=1
        )
        self.lbl_capacity_info.pack(fill="x", padx=20, pady=(2, 4))

        # --- Bagian Tengah: Tabel Antrean Stok (Tampil untuk Admin & Operator) ---
        table_frame = tk.Frame(self.tab_inventory, bg="white")
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)

        columns = ("urut", "nama", "kategori", "jumlah", "waktu", "rekomendasi")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=9)

        self.tree.heading("urut", text="Urutan")
        self.tree.heading("nama", text="Nama Buah")
        self.tree.heading("kategori", text="Klasifikasi Fisiologis")
        self.tree.heading("jumlah", text="Stok (kg)")
        self.tree.heading("waktu", text="Waktu Masuk")
        self.tree.heading("rekomendasi", text="Perlakuan Ruang Penyimpanan")

        self.tree.column("urut", width=60, anchor="center", stretch=False)
        self.tree.column("nama", width=160)
        self.tree.column("kategori", width=190)
        self.tree.column("jumlah", width=80, anchor="center")
        self.tree.column("waktu", width=100, anchor="center")
        self.tree.column("rekomendasi", width=320)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self.on_table_row_click)

        if is_operator:
            # --- Bagian Bawah: Formulir Pengeluaran Buah (Hanya Operator) ---
            form_out = tk.LabelFrame(
                self.tab_inventory, text=" Pengeluaran / Distribusi Buah (Prioritas Stok Terlama / FIFO) ",
                font=("Segoe UI", 10, "bold"), bg="white", padx=15, pady=12
            )
            form_out.pack(fill="x", padx=20, pady=(8, 15))

            tk.Label(form_out, text="Buah yang Dikeluarkan:", font=("Segoe UI", 10), bg="white").grid(row=0, column=0, padx=5)
            self.combo_fruit_out = ttk.Combobox(
                form_out, values=[], state="readonly", width=22, font=("Segoe UI", 10)
            )
            self.combo_fruit_out.grid(row=0, column=1, padx=5)

            tk.Label(form_out, text="Jumlah Keluar (kg):", font=("Segoe UI", 10), bg="white").grid(row=0, column=2, padx=10)
            self.entry_qty_out = tk.Entry(form_out, width=10, font=("Segoe UI", 10), bd=2, relief="groove")
            self.entry_qty_out.grid(row=0, column=3, padx=5)

            tk.Button(
                form_out, text="Keluarkan Stok (FIFO)", font=("Segoe UI", 10, "bold"),
                bg="#d9534f", fg="white", padx=14, pady=4, relief="flat", cursor="hand2",
                command=self.handle_dispatch_fruit
            ).grid(row=0, column=4, padx=12)

            tk.Label(
                form_out, text="*Tips: Klik baris pada tabel di atas untuk memilih buah secara otomatis.",
                font=("Segoe UI", 8, "italic"), fg="#666666", bg="white"
            ).grid(row=1, column=0, columnspan=5, sticky="w", padx=5, pady=(6, 0))

    def on_fruit_selected(self, event=None):
        selected_fruit = self.combo_fruit_in.get()
        f_type = self.manager.get_fruit_type(selected_fruit)
        if f_type == "Klimakterik":
            self.lbl_auto_type.config(text="Klasifikasi Otomatis: Klimakterik (Tinggi Etilen)", fg="#b45309", bg="#fef3c7")
        elif f_type == "Non-Klimakterik":
            self.lbl_auto_type.config(text="Klasifikasi Otomatis: Non-Klimakterik (Rendah Etilen)", fg="#1e6f50", bg="#e8f5e9")
        else:
            self.lbl_auto_type.config(
                text="Tambahkan jenis buah terlebih dahulu.",
                fg="#666666",
                bg="#f8fafc"
            )

    def on_table_row_click(self, event):
        if not hasattr(self, "combo_fruit_out"):
            return
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0], "values")
            self.combo_fruit_out.set(values[1])
            self.entry_qty_out.delete(0, tk.END)
            self.entry_qty_out.insert(0, str(values[3]))

    def handle_add_fruit(self):
        name = self.combo_fruit_in.get()
        qty_str = self.entry_qty_in.get().strip()

        if not name:
            messagebox.showwarning(
                "Jenis Buah Belum Ada",
                "Tambahkan jenis buah terlebih dahulu pada bagian Kelola Jenis Buah."
            )
            return

        if not qty_str.isdigit() or int(qty_str) <= 0:
            messagebox.showwarning("Input Tidak Valid", "Masukkan jumlah berat buah (kg) dalam angka bulat positif!")
            return

        try:
            self.manager.add_fruit_batch(name, int(qty_str))
        except ValueError as err:
            messagebox.showwarning("Kapasitas Penuh", str(err))
            return

        self.entry_qty_in.delete(0, tk.END)
        self.refresh_all_views()

    def refresh_fruit_type_controls(self, selected_name=None):
        fruit_names = self.manager.get_fruit_list()
        self.combo_fruit_in["values"] = fruit_names
        self.combo_delete_fruit["values"] = fruit_names

        if not fruit_names:
            self.combo_fruit_in.set("")
            self.combo_delete_fruit.set("")
            self.btn_add_stock.config(state=tk.DISABLED)
            self.on_fruit_selected()
            return

        self.btn_add_stock.config(state=tk.NORMAL)
        if selected_name in fruit_names:
            self.combo_fruit_in.set(selected_name)
        elif self.combo_fruit_in.get() not in fruit_names:
            self.combo_fruit_in.set(fruit_names[0])

        if self.combo_delete_fruit.get() not in fruit_names:
            self.combo_delete_fruit.set(fruit_names[0])
        self.on_fruit_selected()

    def handle_add_fruit_type(self):
        name = self.entry_new_fruit.get().strip()
        fruit_type = self.combo_new_fruit_type.get()
        success, message = self.manager.add_fruit_type(name, fruit_type)
        if not success:
            messagebox.showwarning("Gagal Menambahkan Jenis", message)
            return

        self.entry_new_fruit.delete(0, tk.END)
        self.refresh_fruit_type_controls(name)
        self.refresh_logs_view()
        messagebox.showinfo("Jenis Buah Ditambahkan", message)

    def handle_delete_fruit_type(self):
        name = self.combo_delete_fruit.get()
        if not name:
            messagebox.showwarning("Pilihan Kosong", "Pilih jenis buah yang ingin dihapus.")
            return

        if not messagebox.askyesno(
            "Konfirmasi Hapus Jenis",
            f"Hapus '{name}' dari daftar jenis buah?\n"
            "Stok yang sudah tercatat tidak ikut dihapus."
        ):
            return

        success, message = self.manager.delete_fruit_type(name)
        if not success:
            messagebox.showwarning("Gagal Menghapus Jenis", message)
            return

        self.refresh_fruit_type_controls()
        self.refresh_inventory_table()
        self.refresh_logs_view()
        messagebox.showinfo("Jenis Buah Dihapus", message)

    def handle_dispatch_fruit(self):
        target_name = self.combo_fruit_out.get()
        qty_str = self.entry_qty_out.get().strip()

        if not target_name:
            messagebox.showwarning("Pilihan Kosong", "Pilih jenis buah yang ingin dikeluarkan terlebih dahulu!")
            return

        if not qty_str.isdigit() or int(qty_str) <= 0:
            messagebox.showwarning("Input Tidak Valid", "Masukkan jumlah berat buah keluar (kg) dalam angka bulat positif!")
            return

        success, msg = self.manager.dispatch_fruit_smart_fifo(target_name, int(qty_str))
        if success:
            self.entry_qty_out.delete(0, tk.END)
            self.refresh_all_views()
            messagebox.showinfo("Distribusi Berhasil", msg)
        else:
            messagebox.showerror("Gagal Mengeluarkan Stok", msg)

    def refresh_inventory_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        available_fruits = set()
        for idx, item in enumerate(self.manager.fruit_queue, start=1):
            available_fruits.add(item.get_name())
            self.tree.insert("", "end", values=(
                f"#{idx}",
                item.get_name(),
                item.get_category(),
                item.get_quantity(),
                item.get_entry_time(),
                item.get_storage_advice()
            ))

        # Perbarui indikator kapasitas 10 ton (10.000 kg)
        total_kg = self.manager.get_total_stock_kg()
        max_kg = self.manager.MAX_CAPACITY_KG
        pct = (total_kg / max_kg) * 100
        self.lbl_capacity_info.config(
            text=f"Kapasitas Ruang Penyimpanan: {total_kg:,} / {max_kg:,} kg ({pct:.1f}%) — Sisa: {max(0, max_kg - total_kg):,} kg",
            fg="#d9534f" if total_kg >= max_kg else "#1e6f50",
            bg="#fef2f2" if total_kg >= max_kg else "#f0fdf4"
        )

        if hasattr(self, "combo_fruit_out"):
            sorted_available = sorted(list(available_fruits))
            self.combo_fruit_out["values"] = sorted_available
            if sorted_available and self.combo_fruit_out.get() not in sorted_available:
                self.combo_fruit_out.current(0)
            elif not sorted_available:
                self.combo_fruit_out.set("")

    # =========================================================================
    # TAB 3: RIWAYAT AKTIVITAS (TUMPUKAN LIFO) & INFO SISTEM
    # =========================================================================
    def build_logs_tab(self):
        tk.Label(
            self.tab_logs, text="Catatan Riwayat Aktivitas Sistem (Urutan Terbaru di Atas / Stack LIFO)",
            font=("Segoe UI", 12, "bold"), fg="#1e6f50", bg="white"
        ).pack(pady=(18, 10), padx=20, anchor="w")

        log_frame = tk.Frame(self.tab_logs, bg="white")
        log_frame.pack(fill="both", expand=True, padx=20, pady=5)

        self.listbox_logs = tk.Listbox(
            log_frame, font=("Consolas", 10), bg="#f8fafc", fg="#222222",
            bd=1, relief="solid", selectbackground="#1e6f50"
        )
        log_scroll = ttk.Scrollbar(log_frame, orient="vertical", command=self.listbox_logs.yview)
        self.listbox_logs.configure(yscrollcommand=log_scroll.set)

        self.listbox_logs.pack(side="left", fill="both", expand=True)
        log_scroll.pack(side="right", fill="y")

        cleanup_frame = tk.LabelFrame(
            self.tab_logs, text=" Bersihkan Data Lama ",
            font=("Segoe UI", 10, "bold"), bg="white", padx=12, pady=8
        )
        cleanup_frame.pack(fill="x", padx=20, pady=(8, 0))

        tk.Label(
            cleanup_frame, text="Hapus data lebih lama dari (hari):",
            font=("Segoe UI", 9), bg="white"
        ).pack(side="left", padx=(0, 6))
        self.cleanup_days_var = tk.StringVar(value="30")
        tk.Spinbox(
            cleanup_frame, from_=1, to=36500, width=7,
            textvariable=self.cleanup_days_var, font=("Segoe UI", 9)
        ).pack(side="left", padx=(0, 12))

        self.cleanup_fruit_var = tk.BooleanVar(master=self.root, value=True)
        self.cleanup_logs_var = tk.BooleanVar(master=self.root, value=True)
        self.cleanup_undated_fruit_var = tk.BooleanVar(master=self.root, value=False)
        tk.Checkbutton(
            cleanup_frame, text="Stok buah", variable=self.cleanup_fruit_var,
            font=("Segoe UI", 9), bg="white"
        ).pack(side="left", padx=4)
        tk.Checkbutton(
            cleanup_frame, text="Riwayat aktivitas", variable=self.cleanup_logs_var,
            font=("Segoe UI", 9), bg="white"
        ).pack(side="left", padx=4)
        tk.Checkbutton(
            cleanup_frame, text="Sertakan stok tanpa tanggal",
            variable=self.cleanup_undated_fruit_var, font=("Segoe UI", 9), bg="white"
        ).pack(side="left", padx=4)
        tk.Button(
            cleanup_frame, text="Bersihkan Data Lama",
            font=("Segoe UI", 9, "bold"), bg="#d9534f", fg="white",
            padx=12, pady=4, relief="flat", cursor="hand2",
            command=self.handle_cleanup_old_data
        ).pack(side="right")

        info_box = tk.LabelFrame(
            self.tab_logs, text=" Informasi Teknologi SACETHYX ",
            font=("Segoe UI", 10, "bold"), bg="white", padx=15, pady=10
        )
        info_box.pack(fill="x", padx=20, pady=(10, 18))

        tk.Label(
            info_box,
            text=(
                "SACETHYX mengintegrasikan sistem penyimpanan atmosfer termodifikasi dengan modul kartrid "
                "adsorben karbon aktif berbasis limbah ampas tebu. Data stok, daftar jenis buah, dan log aktivitas "
                "tersimpan secara otomatis ke berkas lokal 'sachetyx_data.json'."
            ),
            font=("Segoe UI", 9), fg="#444444", bg="white", justify="left", wraplength=860
        ).pack(anchor="w")

    def handle_cleanup_old_data(self):
        try:
            days = int(self.cleanup_days_var.get())
        except ValueError:
            messagebox.showwarning("Umur Tidak Valid", "Masukkan umur data berupa bilangan hari.")
            return

        if days < 1:
            messagebox.showwarning("Umur Tidak Valid", "Umur data minimal 1 hari.")
            return

        clean_fruit = self.cleanup_fruit_var.get()
        clean_logs = self.cleanup_logs_var.get()
        remove_undated_fruit = self.cleanup_undated_fruit_var.get()
        if remove_undated_fruit and not clean_fruit:
            messagebox.showwarning(
                "Pilih Stok Buah",
                "Aktifkan pilihan Stok Buah untuk menyertakan stok tanpa tanggal."
            )
            return
        if not clean_fruit and not clean_logs:
            messagebox.showwarning(
                "Pilih Data", "Pilih stok buah dan/atau riwayat aktivitas yang ingin dibersihkan."
            )
            return

        confirmation = (
            f"Hapus data yang lebih lama dari {days} hari? "
            "Tindakan ini tidak dapat dibatalkan."
        )
        if clean_fruit and remove_undated_fruit:
            confirmation += (
                "\n\nStok tanpa tanggal lengkap juga akan dihapus karena umurnya tidak diketahui."
            )
        if not messagebox.askyesno(
            "Konfirmasi Penghapusan", confirmation
        ):
            return

        removed_fruit, removed_logs = self.manager.cleanup_old_data(
            days,
            clean_fruit=clean_fruit,
            clean_logs=clean_logs,
            remove_undated_fruit=remove_undated_fruit,
        )
        self.refresh_all_views()
        messagebox.showinfo(
            "Pembersihan Selesai",
            f"Stok buah dihapus: {removed_fruit}\n"
            f"Log aktivitas dihapus: {removed_logs}"
        )

    def refresh_logs_view(self):
        self.listbox_logs.delete(0, tk.END)
        for log_entry in reversed(self.manager.activity_stack):
            self.listbox_logs.insert(tk.END, f"  {log_entry}")

    def refresh_all_views(self):
        self.refresh_inventory_table()
        self.refresh_logs_view()


if __name__ == "__main__":
    root = tk.Tk()
    app = SacethyxApp(root)
    root.mainloop()