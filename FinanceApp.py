import csv
import os
import tkinter as tk
from tkinter import messagebox, ttk

# Dosya Ayarları
DB_FILE = "customer_finance_data.csv"
HEADERS = ["Müşteri", "Firma", "Bakiye", "Gecikme", "Proje", "Risk"]


class BackendDeveloperSystem:
    def validate_customer_input_service(self, data):
        required = ["Müşteri", "Firma", "Bakiye", "Gecikme", "Proje"]
        for field in required:
            if not data.get(field) or str(data[field]).strip() == "":
                return False, f"{field} alanı boş bırakılamaz!"
        try:
            b, g, p = float(data["Bakiye"]), int(data["Gecikme"]), int(data["Proje"])
            if b < 0 or g < 0 or p < 0:
                return False, "Değerler negatif olamaz!"
        except ValueError:
            return False, "Sayısal alanlara sadece rakam giriniz!"
        return True, "Başarılı"

    def calculate_risk_service(self, balance, delay_day):
        b, d = float(balance), int(delay_day)
        if b > 50000 or d > 30:
            return "High Risk"
        elif b > 20000 or d > 15:
            return "Medium Risk"
        else:
            return "Low Risk"

    def calculate_dashboard_summary(self, customer_list):
        if not customer_list:
            return {"Total": 0, "High": 0, "Medium": 0, "Low": 0, "AvgB": 0, "MaxB": 0, "MaxD": 0}
        balances = [float(c['Bakiye']) for c in customer_list]
        delays = [int(c['Gecikme']) for c in customer_list]
        risks = [c['Risk'] for c in customer_list]
        return {
            "Total": len(customer_list),
            "High": risks.count("High Risk"),
            "Medium": risks.count("Medium Risk"),
            "Low": risks.count("Low Risk"),
            "AvgB": sum(balances) / len(balances),
            "MaxB": max(balances),
            "MaxD": max(delays)
        }


class ModernYonetimPaneli:
    def __init__(self, root):
        self.root = root
        self.root.title("Customer Finance & Risk Dashboard v5.3")
        self.root.geometry("1250x850")
        self.root.configure(bg="#f8f9fa")
        self.backend = BackendDeveloperSystem()
        self.veritabanini_hazirla()
        self.arayuz_olustur()
        self.listeyi_ve_dashboard_guncelle()

    def veritabanini_hazirla(self):
        """Dosya yoksa, boşsa veya header'ı bozuksa düzgün şekilde oluştur/onar.
        BOM (\ufeff) ile başlayan dosyaları da tolere eder."""
        # Dosya yoksa veya boşsa, sadece header ile yeni dosya oluştur
        if not os.path.exists(DB_FILE) or os.path.getsize(DB_FILE) == 0:
            with open(DB_FILE, mode="w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)
            return

        # Dosya var: header'ı kontrol et (utf-8-sig BOM'u otomatik atar)
        try:
            with open(DB_FILE, mode="r", encoding="utf-8-sig") as f:
                rows = list(csv.reader(f))
        except Exception:
            rows = []

        # Header eşleşiyor mu? Eşleşmiyorsa onar
        if not rows or [c.strip() for c in rows[0]] != HEADERS:
            data_rows = rows  # ilk satır header değilse, hepsi veri kabul edilir
            with open(DB_FILE, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(HEADERS)
                writer.writerows(data_rows)

    def arayuz_olustur(self):
        header = tk.Frame(self.root, bg="#1a73e8", height=60)
        header.pack(fill="x", side="top")
        tk.Label(header, text="Customer Finance & Risk Dashboard", fg="white", bg="#1a73e8",
                 font=("Segoe UI", 16, "bold")).pack(pady=12)

        self.dash_frame = tk.LabelFrame(self.root, text=" REAL-TIME ANALYTICS ", bg="white",
                                        font=("Segoe UI", 10, "bold"))
        self.dash_frame.pack(fill="x", padx=20, pady=10)
        self.dash_labels = {}
        metrics = [("Total Customers", "Total"), ("High Risk", "High"), ("Medium Risk", "Medium"),
                   ("Low Risk", "Low"), ("Avg. Balance", "AvgB"), ("Max Balance", "MaxB"),
                   ("Max Delay", "MaxD")]
        for text, key in metrics:
            f = tk.Frame(self.dash_frame, bg="white")
            f.pack(side="left", expand=True, fill="both", padx=5, pady=10)
            tk.Label(f, text=text, bg="white", font=("Segoe UI", 9)).pack()
            lbl = tk.Label(f, text="0", bg="white", font=("Segoe UI", 12, "bold"), fg="#1a73e8")
            lbl.pack()
            self.dash_labels[key] = lbl

        main_body = tk.Frame(self.root, bg="#f8f9fa")
        main_body.pack(fill="both", expand=True, padx=20, pady=5)
        form_container = tk.LabelFrame(main_body, text=" DATA ENTRY ", bg="white", padx=15, pady=15)
        form_container.pack(side="left", fill="y", padx=(0, 10))

        self.entries = {}
        fields = [("Müşteri Adı", "Müşteri", "Örn: Ahmet Yılmaz"),
                  ("Firma Adı", "Firma", "Örn: ABC A.Ş."),
                  ("Açık Bakiye (₺)", "Bakiye", "Örn: 45000"),
                  ("Gecikme Günü", "Gecikme", "Örn: 15"),
                  ("Aktif Proje", "Proje", "Örn: 3")]
        for label, key, hint in fields:
            tk.Label(form_container, text=label, bg="white", font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(5, 0))
            ent = ttk.Entry(form_container, width=35)
            ent.insert(0, hint)
            ent.config(foreground='grey')
            ent.bind("<FocusIn>", lambda e, en=ent, h=hint: self.on_focus_in(en, h))
            ent.bind("<FocusOut>", lambda e, en=ent, h=hint: self.on_focus_out(en, h))
            ent.pack(fill="x", pady=5)
            self.entries[key] = (ent, hint)

        tk.Button(form_container, text="Müşteri Ekle", command=self.musteri_ekle_flow,
                  bg="#34a853", fg="white", font=("Segoe UI", 10, "bold"),
                  relief="flat", cursor="hand2").pack(fill="x", pady=(15, 5), ipady=8)
        tk.Button(form_container, text="Seçili Kaydı Sil", command=self.kayit_sil_flow,
                  bg="#ea4335", fg="white", font=("Segoe UI", 10, "bold"),
                  relief="flat", cursor="hand2").pack(fill="x", pady=5, ipady=8)
        tk.Button(form_container, text="Formu Temizle", command=self.formu_temizle,
                  bg="#fbbc05", fg="white", font=("Segoe UI", 10, "bold"),
                  relief="flat", cursor="hand2").pack(fill="x", pady=5, ipady=8)
        tk.Button(form_container, text="Test Veri Yükle", command=self.test_verisi_yukle_flow,
                  bg="#1a73e8", fg="white", font=("Segoe UI", 10, "bold"),
                  relief="flat", cursor="hand2").pack(fill="x", pady=5, ipady=8)

        list_container = tk.LabelFrame(main_body, text=" CUSTOMER DATABASE ", bg="white")
        list_container.pack(side="right", fill="both", expand=True)
        cols = ("Müşteri", "Firma", "Bakiye", "Gecikme", "Proje", "Risk")
        self.tree = ttk.Treeview(list_container, columns=cols, show="headings")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")
        self.tree.tag_configure('High Risk', foreground='red')
        self.tree.tag_configure('Medium Risk', foreground='orange')
        self.tree.tag_configure('Low Risk', foreground='green')
        self.tree.pack(side="left", fill="both", expand=True, padx=5, pady=5)

    def on_focus_in(self, entry, hint):
        if entry.get() == hint:
            entry.delete(0, tk.END)
            entry.config(foreground='black')

    def on_focus_out(self, entry, hint):
        if not entry.get():
            entry.insert(0, hint)
            entry.config(foreground='grey')

    def musteri_ekle_flow(self):
        data = {k: (ent.get().strip() if ent.get() != hint else "") for k, (ent, hint) in self.entries.items()}
        is_valid, msg = self.backend.validate_customer_input_service(data)
        if not is_valid:
            messagebox.showerror("Hata", msg)
            return
        data["Risk"] = self.backend.calculate_risk_service(data["Bakiye"], data["Gecikme"])
        with open(DB_FILE, mode="a", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow([data["Müşteri"], data["Firma"], data["Bakiye"],
                                    data["Gecikme"], data["Proje"], data["Risk"]])
        self.listeyi_ve_dashboard_guncelle()
        messagebox.showinfo("Başarılı", f"Kayıt Eklendi: {data['Müşteri']}")

    def kayit_sil_flow(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Uyarı", "Lütfen silinecek müşteriyi seçin!")
            return
        
        # 1. Seçili satırın listedeki sıra numarasını (indeksini) bul (0, 1, 2...)
        selected_index = self.tree.index(selected[0])
        val = self.tree.item(selected[0])["values"]
        
        if messagebox.askyesno("Onay", f"{val[0]} silinsin mi?"):
            with open(DB_FILE, mode="r", encoding="utf-8-sig") as f:
                reader = list(csv.reader(f))
            
            rows = []
            if reader:
                rows.append(reader[0])  # Başlık (header) satırını aynen ekle
                
                # Tabloda gösterilen "geçerli" kayıtların sırasını takip edecek sayaç
                tree_row_index = 0 
                
                for r in reader[1:]:
                    # Dosyadaki bu satırın Treeview'da gösterilen geçerli bir satır olup olmadığını kontrol et
                    # (listeyi_ve_dashboard_guncelle fonksiyonunuzdaki atlama kuralının aynısı)
                    is_valid = len(r) >= 6 and str(r[0]).strip() != "" and str(r[5]).strip() != ""
                    
                    if is_valid:
                        # Eğer dosyadaki geçerli satır sırası, UI'da seçtiğimiz sıraya eşitse
                        if tree_row_index == selected_index:
                            tree_row_index += 1
                            continue  # Bu satırı yeni listeye ekleme (Yani SİL)
                        tree_row_index += 1
                    
                    # Silinmeyen diğer tüm satırları (aynı isimde olsalar bile) listeye ekle
                    rows.append(r)
            
            # 2. Güncellenmiş listeyi dosyaya geri yaz
            with open(DB_FILE, mode="w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows(rows)
            
            self.listeyi_ve_dashboard_guncelle()
            messagebox.showinfo("Bilgi", "Seçili kayıt başarıyla silindi.")

    def formu_temizle(self):
        """Tüm kayıtları veritabanından siler, arayüzü ve form alanlarını sıfırlar."""
        
        # Kullanıcıdan tüm verileri silmek için onay iste        
            # 1. Veritabanını (CSV) sıfırla, sadece başlıkları yaz
        with open(DB_FILE, mode="w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerow(HEADERS)
            
            # 2. Sol taraftaki form giriş alanlarını eski haline (hint metinlerine) döndür
        self.root.focus_set()
        for ent, hint in self.entries.values():
            ent.delete(0, tk.END)
            ent.insert(0, hint)
            ent.config(foreground='grey')
        self.root.update_idletasks()
            
            # 3. Sağ taraftaki tabloyu ve üstteki istatistikleri (Dashboard) sıfırla
        self.listeyi_ve_dashboard_guncelle()
            
        messagebox.showinfo("Başarılı", "Tüm kayıtlar silindi ve sistem sıfırlandı.")

    def test_verisi_yukle_flow(self):
        test_data = [
            ["Ali Koç", "Koç Holding", "80000", "45", "10", "High Risk"],
            ["Veli Can", "Can Ltd", "22000", "16", "2", "Medium Risk"],
            ["Ayşe Yılmaz", "Yılmaz A.Ş.", "5000", "2", "1", "Low Risk"]
        ]
        with open(DB_FILE, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            for row in test_data:
                writer.writerow(row)
        self.listeyi_ve_dashboard_guncelle()

    def listeyi_ve_dashboard_guncelle(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        all_c = []
        if os.path.exists(DB_FILE):
            # utf-8-sig: BOM varsa otomatik atar, yoksa normal utf-8 gibi çalışır
            with open(DB_FILE, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    # Bozuk satırları (eksik alan) atla
                    if not row.get("Müşteri") or not row.get("Risk"):
                        continue
                    all_c.append(row)
                    self.tree.insert("", "end",
                                     values=(row["Müşteri"], row["Firma"], row["Bakiye"],
                                             row["Gecikme"], row["Proje"], row["Risk"]),
                                     tags=(row["Risk"],))
        s = self.backend.calculate_dashboard_summary(all_c)
        self.dash_labels["Total"].config(text=str(s["Total"]))
        self.dash_labels["High"].config(text=str(s["High"]), fg="red")
        self.dash_labels["Medium"].config(text=str(s["Medium"]), fg="orange")
        self.dash_labels["Low"].config(text=str(s["Low"]), fg="green")
        self.dash_labels["AvgB"].config(text=f"{s['AvgB']:.2f} ₺")
        self.dash_labels["MaxB"].config(text=f"{s['MaxB']} ₺")
        self.dash_labels["MaxD"].config(text=f"{s['MaxD']} G")


if __name__ == "__main__":
    root = tk.Tk()
    app = ModernYonetimPaneli(root)
    root.mainloop()
