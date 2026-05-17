# utils/ui/main_window.py
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date, datetime
from tkcalendar import DateEntry

from models import Reservation
from database import Database


class MainWindow:
    def __init__(self):
        self.root = tk.Tk()
        try:
            self.root.iconbitmap(os.path.join(os.path.dirname(__file__), "Icone.ico"))
        except:
            pass

        self.root.title(" Gestion des Réservations - Hôtel Afrique d'Or ")
        self.root.geometry("1200x700")
        self.root.minsize(800, 600)

        self.db = Database()
        self.reservations = self.db.load()
        self.next_id = max([r.id for r in self.reservations], default=0) + 1
        self.create_styles()
        self.create_widgets()
        self.refresh_table()

    # ====================== STYLES ======================
    def create_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Treeview", rowheight=28, font=("Helvetica", 9), background="#FFFFFF", foreground="#000000")
        style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"), background="#000000", foreground="#FFFFFF")
        style.map('Treeview', background=[('selected', '#333333')], foreground=[('selected', '#FFFFFF')])

    # ====================== WIDGETS ======================
    def create_widgets(self):
        # Header
        header = tk.Frame(self.root, bg="#000000", height=100)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(header, text="🏨 Hôtel Afrique d'Or", font=("Helvetica", 28, "bold"),
                 fg="#FFFFFF", bg="#000000").pack(pady=10)
        tk.Label(header, text="Système de Gestion Professionnel des Réservations",
                 font=("Helvetica", 11), fg="#CCCCCC", bg="#000000").pack()

        # Main content
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=12)
        main_frame.columnconfigure(0, weight=1, minsize=350)
        main_frame.columnconfigure(1, weight=2)

        # LEFT SIDE: Formulaire
        left_frame = ttk.Frame(main_frame)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        # Recherche
        search_frame = ttk.LabelFrame(left_frame, text=" 🔍 Recherche Rapide ", padding=10)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(fill=tk.X, pady=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.filter_table())

        # Formulaire
        form = ttk.LabelFrame(left_frame, text=" 📋 Réservation (Nouveau/Modification) ", padding=10)
        form.pack(fill=tk.BOTH, expand=False, pady=10)

        # Ligne 1: Nom Client
        ttk.Label(form, text="Nom Client :", font=("Helvetica", 9, "bold")).grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.name_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.name_var, width=28).grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        # Ligne 2: Email
        ttk.Label(form, text="Email :", font=("Helvetica", 9, "bold")).grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.email_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.email_var, width=28).grid(row=1, column=1, padx=5, pady=5, sticky="ew")

        # Ligne 3: Chambre
        ttk.Label(form, text="N° Chambre :", font=("Helvetica", 9, "bold")).grid(row=2, column=0, sticky="w", padx=5, pady=5)
        self.room_var = tk.StringVar()
        ttk.Entry(form, textvariable=self.room_var, width=28).grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        # Ligne 4: Prix
        ttk.Label(form, text="Prix/Nuit (MAD) :", font=("Helvetica", 9, "bold")).grid(row=3, column=0, sticky="w", padx=5, pady=5)
        self.price_var = tk.StringVar()
        price_entry = ttk.Entry(form, textvariable=self.price_var, width=28)
        price_entry.grid(row=3, column=1, padx=5, pady=5, sticky="ew")
        self.price_var.trace("w", lambda *args: self.calculate_advance())

        # Ligne 5: Date Arrivée
        ttk.Label(form, text="Date Arrivée :", font=("Helvetica", 9, "bold")).grid(row=4, column=0, sticky="w", padx=5, pady=5)
        self.arrival_entry = DateEntry(form, width=28, background="#000000", foreground="white", date_pattern='yyyy-mm-dd')
        self.arrival_entry.grid(row=4, column=1, padx=5, pady=5, sticky="ew")
        self.arrival_entry.bind("<FocusOut>", lambda e: self.calculate_advance())

        # Ligne 6: Date Départ
        ttk.Label(form, text="Date Départ :", font=("Helvetica", 9, "bold")).grid(row=5, column=0, sticky="w", padx=5, pady=5)
        self.departure_entry = DateEntry(form, width=28, background="#000000", foreground="white", date_pattern='yyyy-mm-dd')
        self.departure_entry.grid(row=5, column=1, padx=5, pady=5, sticky="ew")
        self.departure_entry.bind("<FocusOut>", lambda e: self.calculate_advance())

        # Ligne 7: Avance
        ttk.Label(form, text="Avance 15% :", font=("Helvetica", 9, "bold")).grid(row=6, column=0, sticky="w", padx=5, pady=5)
        self.advance_var = tk.StringVar(value="0 MAD")
        ttk.Label(form, textvariable=self.advance_var, font=("Helvetica", 11, "bold"),
                 foreground="#FFFFFF", background="#333333").grid(row=6, column=1, padx=5, pady=5, sticky="ew")

        # Configure column weights
        form.columnconfigure(1, weight=1)

        # Boutons
        btn_frame = ttk.Frame(form)
        btn_frame.grid(row=7, column=0, columnspan=2, pady=12, sticky="ew")

        ttk.Button(btn_frame, text="➕ Ajouter", command=self.add_reservation).pack(side=tk.LEFT, padx=3, expand=True, fill=tk.BOTH)
        ttk.Button(btn_frame, text="✏️ Modifier", command=self.update_reservation).pack(side=tk.LEFT, padx=3, expand=True, fill=tk.BOTH)
        ttk.Button(btn_frame, text="🗑 Supprimer", command=self.delete_reservation).pack(side=tk.LEFT, padx=3, expand=True, fill=tk.BOTH)
        ttk.Button(btn_frame, text="🧹 Effacer", command=self.clear_fields).pack(side=tk.LEFT, padx=3, expand=True, fill=tk.BOTH)
        ttk.Button(btn_frame, text="🏨 Réservations", command=self.show_reserved_rooms).pack(side=tk.LEFT, padx=3, expand=True, fill=tk.BOTH)

        # RIGHT SIDE: Tableau
        right_frame = ttk.Frame(main_frame)
        right_frame.grid(row=0, column=1, sticky="nsew")

        table_frame = ttk.LabelFrame(right_frame, text=" 📊 Liste des Réservations ", padding=10)
        table_frame.pack(fill=tk.BOTH, expand=False, pady=10, padx=5)

        columns = ("ID", "Client", "Chambre", "Arrivée", "Départ", "Prix/Nuit", "Total", "Avance")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=13)

        widths = [60, 115, 85, 90, 90, 90, 90, 88]
        for col, w in zip(columns, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center", stretch=False)

        # Scrollbars
        vsb = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        hsb = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.tree.bind('<Button-1>', self.prevent_column_resize, add='+')
        self.tree.bind('<B1-Motion>', self.prevent_column_resize, add='+')

    # ====================== MÉTHODES ======================
    def calculate_advance(self):
        """Calcule automatiquement 15% du montant total"""
        try:
            price = float(self.price_var.get().strip() or 0)
            arrival = self.arrival_entry.get_date().isoformat()
            departure = self.departure_entry.get_date().isoformat()
            
            arrival_dt = datetime.strptime(arrival, "%Y-%m-%d")
            departure_dt = datetime.strptime(departure, "%Y-%m-%d")
            nights = (departure_dt - arrival_dt).days
            
            if nights > 0 and price > 0:
                total = nights * price
                advance = round(total * 0.15, 2)
                self.advance_var.set(f"{advance} MAD")
            else:
                self.advance_var.set("0 MAD")
        except:
            self.advance_var.set("0 MAD")

    def prevent_column_resize(self, event):
        """Empêche le redimensionnement des colonnes"""
        if self.tree.identify_region(event.x, event.y) == "separator":
            return "break"

    def is_room_available(self, room_number, arrival, departure, exclude_id=None):
        for res in self.reservations:
            if getattr(res, 'id', None) == exclude_id:
                continue
            if res.room_number == room_number:
                if not (departure <= res.arrival_date or arrival >= res.departure_date):
                    return False
        return True

    def add_reservation(self):
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()

        if not name:
            messagebox.showerror("Erreur", "Nom du client obligatoire")
            return
        if not email or "@" not in email:
            messagebox.showerror("Erreur", "Email valide obligatoire")
            return

        try:
            room = int(self.room_var.get().strip())
        except ValueError:
            messagebox.showerror("Erreur", "Numéro de chambre invalide")
            return
        
        if room < 1 or room > 150:
            messagebox.showerror("Erreur", "Numéro de chambre doit être entre 1 et 150")
            return
        
        try:
            price = float(self.price_var.get().strip() or 100.0)
        except ValueError:
            messagebox.showerror("Erreur", "Prix invalide")
            return

        arrival = self.arrival_entry.get_date().isoformat()
        departure = self.departure_entry.get_date().isoformat()
         
        if arrival >= departure:
            messagebox.showerror("Erreur", "La date de départ doit être après l'arrivée")
            return

        if not self.is_room_available(room, arrival, departure):
            messagebox.showerror("Conflit", f"❌ Chambre {room} est déjà réservée du {arrival} au {departure}")
            return

        try:
            advance_str = self.advance_var.get().strip().replace(" MAD", "")
            advance = float(advance_str or 0)
        except ValueError:
            messagebox.showerror("Erreur", "Montant avance invalide")
            return

        new_res = Reservation(name.title(), room, arrival, departure, self.next_id, price, email, advance)

        if advance < new_res.advance_required:
            messagebox.showerror("Erreur", f"Avance insuffisante! Minimum: {new_res.advance_required} MAD (15% de {new_res.total_price} MAD)")
            return

        self.reservations.append(new_res)
        self.next_id += 1

        self.db.save(self.reservations)
        self.refresh_table()
        self.clear_fields()
        self.status_var.set(f"✅ Réservation ID {new_res.id} ajoutée avec succès")

    def update_reservation(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Sélectionnez une réservation")
            return

        res_id = int(self.tree.item(selected[0], "values")[0])
        res_to_update = next((r for r in self.reservations if r.id == res_id), None)
        if not res_to_update:
            return

        name = self.name_var.get().strip()
        email = self.email_var.get().strip()

        if not name or not email or "@" not in email:
            messagebox.showerror("Erreur", "Nom et email valides obligatoires")
            return

        try:
            room = int(self.room_var.get().strip())
        except ValueError:
            messagebox.showerror("Erreur", "Numéro de chambre invalide")
            return

        if room < 1 or room > 150:
            messagebox.showerror("Erreur", "Numéro de chambre doit être entre 1 et 150")
            return

        arrival = self.arrival_entry.get_date().isoformat()
        departure = self.departure_entry.get_date().isoformat()

        if arrival >= departure:
            messagebox.showerror("Erreur", "Données invalides")
            return
        if not self.is_room_available(room, arrival, departure, exclude_id=res_id):
            messagebox.showerror("Conflit", f"❌ Chambre {room} est déjà réservée du {arrival} au {departure}")
            return

        try:
            advance_str = self.advance_var.get().strip().replace(" MAD", "")
            advance = float(advance_str or 0)
        except ValueError:
            messagebox.showerror("Erreur", "Montant avance invalide")
            return

        res_to_update.client_name = name.title()
        res_to_update.client_email = email
        res_to_update.room_number = room
        res_to_update.arrival_date = arrival
        res_to_update.departure_date = departure
        res_to_update.price_per_night = float(self.price_var.get().strip() or 100.0)
        res_to_update.advance_paid = advance

        if advance < res_to_update.advance_required:
            messagebox.showerror("Erreur", f"Avance insuffisante! Minimum: {res_to_update.advance_required} MAD (15% de {res_to_update.total_price} MAD)")
            return

        self.db.save(self.reservations)
        self.refresh_table()
        self.clear_fields()
        self.status_var.set(f"✅ Réservation ID {res_id} modifiée")

    def delete_reservation(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Sélectionnez une réservation")
            return
        if not messagebox.askyesno("Confirmation", "Supprimer cette réservation ?"):
            return

        res_id = int(self.tree.item(selected[0], "values")[0])
        self.reservations = [r for r in self.reservations if r.id != res_id]

        self.db.save(self.reservations)
        self.refresh_table()
        self.clear_fields()
        self.status_var.set(f"🗑 Réservation ID {res_id} supprimée")

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        sorted_res = sorted(self.reservations, key=lambda r: r.id)
        for res in sorted_res:
            self.tree.insert("", tk.END, values=(
                res.id,
                res.client_name,
                res.room_number,
                res.arrival_date,
                res.departure_date,
                f"{res.price_per_night} MAD",
                f"{res.total_price} MAD",
                f"{res.advance_paid} MAD"
            ))

    def filter_table(self):
        term = self.search_var.get().lower().strip()
        for item in self.tree.get_children():
            self.tree.delete(item)
        if not term:
            self.refresh_table()
            return
        filtered = [r for r in self.reservations
                    if term in r.client_name.lower() or term in str(r.room_number)]
        for r in sorted(filtered, key=lambda x: x.id):
            self.tree.insert("", tk.END, values=(
                r.id, r.client_name, r.room_number,
                r.arrival_date, r.departure_date,
                f"{r.price_per_night} MAD",
                f"{r.total_price} MAD",
                f"{r.advance_paid} MAD"
            ))

    def on_select(self, event):
        selected = self.tree.selection()
        if selected:
            values = self.tree.item(selected[0], "values")
            self.name_var.set(values[1])
            self.room_var.set(values[2])
            self.arrival_entry.set_date(values[3])
            self.departure_entry.set_date(values[4])
            self.price_var.set(values[5].replace(" MAD", ""))
            self.calculate_advance()
            # Récupérer email depuis les réservations
            res = next((r for r in self.reservations if r.id == int(values[0])), None)
            if res:
                self.email_var.set(res.client_email)

    def clear_fields(self):
        self.name_var.set("")
        self.email_var.set("")
        self.room_var.set("")
        self.price_var.set("")
        self.advance_var.set("0 MAD")
        today = date.today()
        self.arrival_entry.set_date(today)
        self.departure_entry.set_date(today)

    def show_reserved_rooms(self):
        """Affiche les chambres réservées avec infos client"""
        window = tk.Toplevel(self.root)
        window.title("Réservations")
        window.geometry("900x600")
        window.minsize(800, 500)

        try:     
           window.iconbitmap(os.path.join(os.path.dirname(__file__), "home.ico"))  
        except:
            pass


        # Frame pour les options
        option_frame = ttk.Frame(window, padding=10)
        option_frame.pack(fill=tk.X)

        ttk.Label(option_frame, text="Afficher les réservations de la chambre :").pack(side=tk.LEFT, padx=5)
        room_var = tk.StringVar()
        room_spin = ttk.Spinbox(option_frame, from_=1, to=150, width=10, textvariable=room_var)
        room_spin.set(1)
        room_spin.pack(side=tk.LEFT, padx=5)

        # Frame pour les résultats
        result_frame = ttk.LabelFrame(window, text=" Résultats ", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Text widget avec scrollbar
        scrollbar = ttk.Scrollbar(result_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        result_text = tk.Text(result_frame, height=25, yscrollcommand=scrollbar.set,
                             font=("Courier", 9), bg="#f8f9fa", wrap=tk.WORD)
        result_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=result_text.yview)

        def show_reservations():
            try:
                room_num = int(room_var.get())
                if room_num < 1 or room_num > 150:
                    result_text.config(state=tk.NORMAL)
                    result_text.delete("1.0", tk.END)
                    result_text.insert(tk.END, "❌ Erreur: Numéro de chambre doit être entre 1 et 150")
                    result_text.config(state=tk.DISABLED)
                    return
            except ValueError:
                result_text.config(state=tk.NORMAL)
                result_text.delete("1.0", tk.END)
                result_text.insert(tk.END, "❌ Erreur: Veuillez entrer un numéro valide")
                result_text.config(state=tk.DISABLED)
                return

            result_text.config(state=tk.NORMAL)
            result_text.delete("1.0", tk.END)

            room_reservations = [r for r in self.reservations if r.room_number == room_num]
            room_reservations = sorted(room_reservations, key=lambda r: r.arrival_date)

            text = f"{'='*80}\n"
            text += f" RÉSERVATIONS {room_num}\n"
            text += f"{'='*80}\n\n"

            if room_reservations:
                text += f"Total: {len(room_reservations)} réservation(s)\n"
                text += f"{'-'*80}\n\n"
                for i, res in enumerate(room_reservations, 1):
                    text += f"📌 Réservation #{i} (ID: {res.id})\n"
                    text += f"   Nom Client: {res.client_name}\n"
                    text += f"   Email: {res.client_email}\n"
                    text += f"   Arrivée: {res.arrival_date}\n"
                    text += f"   Départ: {res.departure_date}\n"
                    text += f"   Prix/Nuit: {res.price_per_night} MAD\n"
                    text += f"   Total: {res.total_price} MAD\n"
                    text += f"   Avance Payée: {res.advance_paid} MAD\n"
                    text += f"   Avance Requise: {res.advance_required} MAD\n"
                    text += f"{'-'*80}\n\n"
            else:
                text += "✅ Aucune réservation pour cette chambre!\n"
                text += "(La chambre est complètement libre)"

            result_text.insert(tk.END, text)
            result_text.config(state=tk.DISABLED)

        ttk.Button(option_frame, text="🔍 Afficher", command=show_reservations).pack(side=tk.LEFT, padx=5)
        show_reservations()

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW",
                           lambda: (self.db.save(self.reservations), self.root.destroy()))
        self.root.mainloop()
