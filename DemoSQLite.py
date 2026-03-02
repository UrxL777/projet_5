import tkinter as tk
from tkinter import messagebox
import sqlite3

# -------------------------------
# Connexion SQLite
# -------------------------------
sqlite_conn = sqlite3.connect("champions_league.db")
sqlite_cursor = sqlite_conn.cursor()

sqlite_cursor.execute("""
CREATE TABLE IF NOT EXISTS utilisateurs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nom TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    telephone TEXT UNIQUE NOT NULL,
    motdepasse TEXT NOT NULL
)
""")
sqlite_conn.commit()

# -------------------------------
# Utilitaires
# -------------------------------

def valider_email(email):
    import re
    return re.match(r'^[\w\.-]+@[\w\.-]+\.\w{2,}$', email) is not None

def valider_telephone(tel):
    import re
    return re.match(r'^\d{8,10}$', tel) is not None

def hasher_motdepasse(motdepasse):
    import hashlib
    return hashlib.sha256(motdepasse.encode()).hexdigest()

# Variable globale pour l'utilisateur connecté
utilisateur_connecte = {"nom": None}

# -------------------------------
# Fonctions principales
# -------------------------------

def show_frame(frame):
    frame.tkraise()

def register_user(nom, email, telephone, motdepasse):
    nom = nom.strip()
    email = email.strip()
    telephone = telephone.strip()

    if not nom or not email or not telephone or not motdepasse:
        messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs.")
        return

    if not valider_email(email):
        messagebox.showwarning("Email invalide", "Veuillez entrer un email valide.")
        return

    if not valider_telephone(telephone):
        messagebox.showwarning("Téléphone invalide", "Le numéro doit contenir entre 8 et 10 chiffres (ex: 0555489483).")
        return

    if len(motdepasse) < 6:
        messagebox.showwarning("Mot de passe faible", "Le mot de passe doit contenir au moins 6 caractères.")
        return

    mdp_hash = hasher_motdepasse(motdepasse)

    try:
        sqlite_cursor.execute(
            "INSERT INTO utilisateurs (nom, email, telephone, motdepasse) VALUES (?, ?, ?, ?)",
            (nom, email, telephone, mdp_hash)
        )
        sqlite_conn.commit()
        messagebox.showinfo("Succès", "Compte créé avec succès !")
        entry_nom.delete(0, tk.END)
        entry_email.delete(0, tk.END)
        entry_tel.delete(0, tk.END)
        entry_pass.delete(0, tk.END)
        show_frame(frame_accueil)
    except sqlite3.IntegrityError:
        messagebox.showerror("Erreur", "Cet email ou ce numéro de téléphone est déjà utilisé.")
    except Exception as e:
        messagebox.showerror("Erreur", f"Impossible de créer le compte : {e}")

def login_user(identifiant, motdepasse):
    identifiant = identifiant.strip()

    if not identifiant or not motdepasse:
        messagebox.showwarning("Champs manquants", "Veuillez remplir tous les champs.")
        return

    mdp_hash = hasher_motdepasse(motdepasse)

    try:
        sqlite_cursor.execute(
            "SELECT * FROM utilisateurs WHERE (email=? OR telephone=?) AND motdepasse=?",
            (identifiant, identifiant, mdp_hash)
        )
        user = sqlite_cursor.fetchone()

        if user:
            utilisateur_connecte["nom"] = user[1]
            label_bienvenue.config(text=f"Bienvenue, {user[1]} !")
            entry_identifiant.delete(0, tk.END)
            entry_login_pass.delete(0, tk.END)
            show_frame(frame_main)
        else:
            messagebox.showerror("Échec", "Identifiants incorrects.")
    except Exception as e:
        messagebox.showerror("Erreur", f"Erreur lors de la connexion : {e}")

def deconnecter():
    utilisateur_connecte["nom"] = None
    label_bienvenue.config(text="Page principale")
    text_area.delete("1.0", tk.END)
    show_frame(frame_accueil)

def reserver_ticket():
    if utilisateur_connecte["nom"]:
        messagebox.showinfo("Réservation", f"Ticket réservé pour {utilisateur_connecte['nom']} !")
    else:
        messagebox.showwarning("Non connecté", "Veuillez vous connecter d'abord.")

def afficher_matchs():
    text_area.delete("1.0", tk.END)
    matchs = [
        "Real Madrid vs Manchester City – Quart de finale",
        "Paris SG vs Bayern Munich – Huitième de finale",
        "Inter Milan vs FC Barcelone – Demi-finale"
    ]
    text_area.insert(tk.END, "=== Matchs Ligue des Champions ===\n")
    for m in matchs:
        text_area.insert(tk.END, f"{m}\n")

# -------------------------------
# Interface Tkinter avec Frames
# -------------------------------

root = tk.Tk()
root.title("Champions League - Application")
root.resizable(False, False)

frame_accueil  = tk.Frame(root, padx=30, pady=20)
frame_register = tk.Frame(root, padx=30, pady=20)
frame_login    = tk.Frame(root, padx=30, pady=20)
frame_main     = tk.Frame(root, padx=30, pady=20)

for frame in (frame_accueil, frame_register, frame_login, frame_main):
    frame.grid(row=0, column=0, sticky="nsew")

# --------------------------------
# Frame Accueil
# --------------------------------
tk.Label(frame_accueil, text="Bienvenue !", font=("Arial", 16)).pack(pady=20)
tk.Button(frame_accueil, text="Se connecter",    command=lambda: show_frame(frame_login)).pack(pady=10)
tk.Button(frame_accueil, text="Créer un compte", command=lambda: show_frame(frame_register)).pack(pady=10)

# --------------------------------
# Frame Register
# --------------------------------
tk.Label(frame_register, text="Créer un compte", font=("Arial", 14)).pack(pady=10)

tk.Label(frame_register, text="Nom et Prénoms").pack()
entry_nom = tk.Entry(frame_register)
entry_nom.pack()

tk.Label(frame_register, text="Email").pack()
entry_email = tk.Entry(frame_register)
entry_email.pack()

tk.Label(frame_register, text="Téléphone").pack()
entry_tel = tk.Entry(frame_register)
entry_tel.pack()

tk.Label(frame_register, text="Mot de passe").pack()
entry_pass = tk.Entry(frame_register, show="*")
entry_pass.pack()

tk.Button(frame_register, text="Valider",
          command=lambda: register_user(
              entry_nom.get(), entry_email.get(),
              entry_tel.get(), entry_pass.get()
          )).pack(pady=10)
tk.Button(frame_register, text="Retour", command=lambda: show_frame(frame_accueil)).pack()

# --------------------------------
# Frame Login
# --------------------------------
tk.Label(frame_login, text="Connexion", font=("Arial", 14)).pack(pady=10)

tk.Label(frame_login, text="Email ou Téléphone").pack()
entry_identifiant = tk.Entry(frame_login)
entry_identifiant.pack()

tk.Label(frame_login, text="Mot de passe").pack()
entry_login_pass = tk.Entry(frame_login, show="*")
entry_login_pass.pack()

tk.Button(frame_login, text="Se connecter",
          command=lambda: login_user(
              entry_identifiant.get(), entry_login_pass.get()
          )).pack(pady=10)
tk.Button(frame_login, text="Retour", command=lambda: show_frame(frame_accueil)).pack()

# --------------------------------
# Frame Main
# --------------------------------
label_bienvenue = tk.Label(frame_main, text="Page principale", font=("Arial", 14))
label_bienvenue.pack(pady=10)

tk.Button(frame_main, text="Réserver un ticket", command=reserver_ticket).pack(pady=5)
tk.Button(frame_main, text="Afficher les matchs", command=afficher_matchs).pack(pady=5)

text_area = tk.Text(frame_main, width=50, height=15)
text_area.pack(pady=10)

tk.Button(frame_main, text="Déconnexion", command=deconnecter).pack()

# --------------------------------
# Lancement
# --------------------------------
show_frame(frame_accueil)
root.mainloop()