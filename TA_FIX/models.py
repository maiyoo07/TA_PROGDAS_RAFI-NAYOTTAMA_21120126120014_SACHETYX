class AdminUser:
    """Kelas untuk merepresentasikan akun pengelola dengan prinsip Enkapsulasi"""
    def __init__(self, username, password, role="Operator"):
        # Atribut privat agar tidak bisa diakses/diubah sembarangan dari luar kelas
        self.__username = username
        self.__password = password
        self.__role = role

    def get_username(self):
        return self.__username

    def get_role(self):
        return self.__role

    def verify_password(self, input_password):
        """Memverifikasi kecocokan kata sandi secara internal di dalam kelas"""
        return self.__password == input_password


class StorageItem:
    """Kelas Induk (Parent Class) untuk item buah yang disimpan di ruang SACETHYX"""
    def __init__(self, name, quantity, entry_time, entry_datetime=None):
        # Enkapsulasi (Atribut privat)
        self.__name = name
        self.__quantity = quantity
        self.__entry_time = entry_time
        self.__entry_datetime = entry_datetime

    # Metode Getter & Setter
    def get_name(self):
        return self.__name

    def get_quantity(self):
        return self.__quantity

    def set_quantity(self, new_qty):
        if new_qty >= 0:
            self.__quantity = new_qty

    def get_entry_time(self):
        return self.__entry_time

    def get_entry_datetime(self):
        return self.__entry_datetime

    def get_category(self):
        return "Umum"

    def get_type_key(self):
        return "Umum"

    def get_storage_advice(self):
        return "Simpan pada suhu ruang terkontrol."

    def to_dict(self):
        """Mengubah objek menjadi dictionary untuk disimpan ke file JSON"""
        data = {
            "name": self.__name,
            "quantity": self.__quantity,
            "entry_time": self.__entry_time,
            "type": self.get_type_key()
        }
        if self.__entry_datetime is not None:
            data["entry_datetime"] = self.__entry_datetime
        return data


class ClimactericFruit(StorageItem):
    """Kelas Turunan 1: Buah Klimakterik (menghasilkan gas etilen tinggi)"""
    def get_category(self):
        return "Klimakterik (Tinggi Etilen)"

    def get_type_key(self):
        return "Klimakterik"

    # Polimorfisme: Menimpa (override) metode kelas induk
    def get_storage_advice(self):
        return "Aktifkan penyaringan Kartrid Karbon Aktif Ampas Tebu secara maksimal."


class NonClimactericFruit(StorageItem):
    """Kelas Turunan 2: Buah Non-Klimakterik (rendah etilen)"""
    def get_category(self):
        return "Non-Klimakterik (Rendah Etilen)"

    def get_type_key(self):
        return "Non-Klimakterik"

    # Polimorfisme: Menimpa (override) metode kelas induk
    def get_storage_advice(self):
        return "Fokus pada kestabilan suhu dingin dan kelembapan udara."