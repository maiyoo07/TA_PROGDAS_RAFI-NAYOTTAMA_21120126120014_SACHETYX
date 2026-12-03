import json
import os
from collections import deque
from datetime import datetime, timedelta
from models import AdminUser, ClimactericFruit, NonClimactericFruit


class StorageManager:
    """Mengelola data stok (Antrean FIFO), riwayat aktivitas (Tumpukan LIFO), dan file JSON"""
    MAX_CAPACITY_KG = 10000  # Batas maksimal penyimpanan: 10 ton = 10.000 kg

    def __init__(self, data_filename="sachetyx_data.json"):
        base_dir = os.path.dirname(os.path.abspath(__file__))
        self.data_file = os.path.join(base_dir, data_filename)

        # Array berisi objek AdminUser (OOP I - Object & Encapsulation)
        self.users = [
            AdminUser("admin", "sachetyx2026", "Administrator Utama"),
            AdminUser("operator", "undip123", "Operator Ruangan")
        ]

        self.fruit_database = {}

        # Struktur Data Antrean (Queue / FIFO) & Tumpukan (Stack / LIFO)
        self.fruit_queue = deque()
        self.activity_stack = []

        # Kondisi Awal Sensor & Kartrid
        self.cartridge_health = 94
        self.ethylene_val = 1.2

        self.load_data()

    def authenticate(self, username, password):
        """Memverifikasi login dan mengembalikan objek AdminUser jika cocok"""
        for user in self.users:
            if user.get_username() == username and user.verify_password(password):
                return user
        return None

    def get_fruit_list(self):
        return sorted(list(self.fruit_database.keys()))

    def get_fruit_type(self, fruit_name):
        return self.fruit_database.get(fruit_name)

    def get_total_stock_kg(self):
        """Menghitung total berat seluruh buah di ruang penyimpanan saat ini (kg)"""
        return sum(item.get_quantity() for item in self.fruit_queue)

    def add_fruit_type(self, name, fruit_type):
        name = name.strip() if isinstance(name, str) else ""
        if not name:
            return False, "Nama buah wajib diisi."
        if fruit_type not in ("Klimakterik", "Non-Klimakterik"):
            return False, "Pilih klasifikasi buah yang tersedia."
        if any(existing.lower() == name.lower() for existing in self.fruit_database):
            return False, f"Jenis buah '{name}' sudah ada di daftar."

        self.fruit_database[name] = fruit_type
        self.push_log(f"Menambahkan jenis buah '{name}' ({fruit_type}) ke daftar.")
        return True, f"Jenis buah '{name}' berhasil ditambahkan."

    def delete_fruit_type(self, name):
        if not isinstance(name, str) or not name.strip():
            return False, "Pilih jenis buah yang valid."
        existing_name = next(
            (existing for existing in self.fruit_database if existing.lower() == name.lower()),
            None
        )
        if existing_name is None:
            return False, "Jenis buah tidak ditemukan di daftar."
        del self.fruit_database[existing_name]
        self.push_log(f"Menghapus jenis buah '{existing_name}' dari daftar.")
        return True, f"Jenis buah '{existing_name}' berhasil dihapus dari daftar."

    def push_log(self, message):
        """Menambahkan catatan aktivitas ke puncak Tumpukan (LIFO) dan menyimpan ke JSON"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.activity_stack.append(f"[{timestamp}] {message}")
        self.save_data()

    def add_fruit_batch(self, name, qty):
        """Membuat objek buah sesuai klasifikasi otomatis dan memasukkannya ke Antrean"""
        f_type = self.get_fruit_type(name)
        if f_type not in ("Klimakterik", "Non-Klimakterik"):
            raise ValueError("Jenis buah harus ditambahkan ke daftar terlebih dahulu.")

        current_total = self.get_total_stock_kg()
        if current_total + qty > self.MAX_CAPACITY_KG:
            sisa_kapasitas = max(0, self.MAX_CAPACITY_KG - current_total)
            raise ValueError(
                f"Kapasitas ruang penyimpanan maksimal 10 ton (10.000 kg)!\n"
                f"Stok terpakai saat ini: {current_total:,} kg\n"
                f"Sisa kapasitas tersedia: {sisa_kapasitas:,} kg"
            )

        created_at = datetime.now().astimezone()
        now = created_at.strftime("%H:%M:%S")

        if f_type == "Klimakterik":
            item = ClimactericFruit(name, qty, now, created_at.isoformat(timespec="seconds"))
        else:
            item = NonClimactericFruit(name, qty, now, created_at.isoformat(timespec="seconds"))

        self.fruit_queue.append(item)
        self.push_log(f"Menambahkan {qty} kg {name} ({f_type}) ke ruang penyimpanan.")

    def cleanup_old_data(
        self, days, clean_fruit=True, clean_logs=True, remove_undated_fruit=False
    ):
        """Menghapus stok dan/atau log yang memiliki tanggal lebih lama dari batas umur."""
        if days < 1:
            raise ValueError("Umur minimum data harus 1 hari.")

        cutoff = datetime.now().astimezone() - timedelta(days=days)
        removed_fruit = 0
        removed_logs = 0

        if clean_fruit:
            retained_fruit = deque()
            for item in self.fruit_queue:
                try:
                    entered_at = datetime.fromisoformat(item.get_entry_datetime())
                    if entered_at.tzinfo is None:
                        entered_at = entered_at.astimezone()
                except (TypeError, ValueError):
                    if remove_undated_fruit:
                        removed_fruit += 1
                    else:
                        retained_fruit.append(item)
                    continue

                if entered_at < cutoff:
                    removed_fruit += 1
                else:
                    retained_fruit.append(item)
            self.fruit_queue = retained_fruit

        if clean_logs:
            retained_logs = []
            for log_entry in self.activity_stack:
                try:
                    logged_at = datetime.strptime(
                        log_entry[1:20], "%Y-%m-%d %H:%M:%S"
                    ).astimezone()
                except (IndexError, TypeError, ValueError):
                    retained_logs.append(log_entry)
                    continue

                if logged_at < cutoff:
                    removed_logs += 1
                else:
                    retained_logs.append(log_entry)
            self.activity_stack = retained_logs

        if removed_fruit or removed_logs:
            self.save_data()

        return removed_fruit, removed_logs

    def dispatch_fruit_smart_fifo(self, target_name, out_qty):
        """
        Mengeluarkan buah pilihan berdasarkan prinsip Masuk Pertama Keluar Pertama (FIFO).
        Mengembalikan pasangan (status_berhasil, pesan_keterangan).
        """
        if not self.fruit_queue:
            return False, "Tidak ada buah di dalam ruang penyimpanan."

        total_available = sum(
            item.get_quantity() for item in self.fruit_queue
            if item.get_name().lower() == target_name.lower()
        )

        if total_available == 0:
            return False, f"Buah '{target_name}' tidak tersedia di dalam ruang penyimpanan."

        if out_qty > total_available:
            return False, f"Total stok '{target_name}' yang tersedia hanya {total_available} kg."

        remaining_to_dispatch = out_qty
        updated_queue = deque()

        while self.fruit_queue:
            current_item = self.fruit_queue.popleft()

            if current_item.get_name().lower() == target_name.lower() and remaining_to_dispatch > 0:
                batch_qty = current_item.get_quantity()
                if batch_qty <= remaining_to_dispatch:
                    remaining_to_dispatch -= batch_qty
                else:
                    current_item.set_quantity(batch_qty - remaining_to_dispatch)
                    remaining_to_dispatch = 0
                    updated_queue.append(current_item)
            else:
                updated_queue.append(current_item)

        self.fruit_queue = updated_queue
        self.push_log(f"Mengeluarkan {out_qty} kg {target_name} (Prioritas stok terlama / FIFO).")
        return True, "Berhasil mengeluarkan buah."

    def save_data(self):
        """Menyimpan seluruh kondisi aplikasi ke file JSON"""
        data = {
            "cartridge_health": self.cartridge_health,
            "ethylene_val": self.ethylene_val,
            "fruit_queue": [item.to_dict() for item in self.fruit_queue],
            "activity_stack": self.activity_stack,
            "fruit_database": self.fruit_database
        }
        try:
            with open(self.data_file, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=4)
        except Exception as e:
            print(f"Gagal menyimpan data JSON: {e}")

    def load_data(self):
        """Memuat data dari file JSON saat aplikasi dibuka"""
        if not os.path.exists(self.data_file):
            self.push_log("Inisialisasi sistem baru. Berkas penyimpanan JSON dibuat otomatis.")
            return

        try:
            with open(self.data_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            self.cartridge_health = data.get("cartridge_health", 94)
            self.ethylene_val = data.get("ethylene_val", 1.2)
            self.activity_stack = data.get("activity_stack", [])
            has_fruit_database = "fruit_database" in data
            if has_fruit_database:
                saved_fruit_database = data["fruit_database"]
                if not isinstance(saved_fruit_database, dict) or not all(
                    isinstance(name, str)
                    and name.strip()
                    and fruit_type in ("Klimakterik", "Non-Klimakterik")
                    for name, fruit_type in saved_fruit_database.items()
                ):
                    raise ValueError("Format daftar jenis buah di JSON tidak valid.")
                self.fruit_database = saved_fruit_database

            self.fruit_queue.clear()
            for item_dict in data.get("fruit_queue", []):
                name = item_dict["name"]
                qty = item_dict["quantity"]
                entry_time = item_dict["entry_time"]
                entry_datetime = item_dict.get("entry_datetime")
                f_type = item_dict.get("type", "Klimakterik")

                if f_type == "Klimakterik":
                    obj = ClimactericFruit(name, qty, entry_time, entry_datetime)
                else:
                    obj = NonClimactericFruit(name, qty, entry_time, entry_datetime)
                self.fruit_queue.append(obj)

            if not has_fruit_database:
                for item in self.fruit_queue:
                    self.fruit_database.setdefault(item.get_name(), item.get_type_key())
                self.save_data()

        except Exception as e:
            print(f"Gagal membaca data JSON: {e}")
            self.push_log("Terjadi kesalahan saat memuat berkas JSON, memulai dengan data kosong.")