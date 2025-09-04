# 📩 Agent Mail → MongoDB  

Un agent **Python** qui se connecte à une boîte **Gmail** via **IMAP**, filtre les mails non lus d’un expéditeur donné, extrait les pièces jointes **CSV**, et insère chaque ligne dans **MongoDB**.  

---

## ⚙️ Prérequis  
- 🐳 Docker + Docker Compose  
- 🐍 Python 3.12+  
- 📧 Gmail avec IMAP activé + mot de passe d’application  
- 🔑 Fichier `.env` basé sur `.env.example`  

---

## 📂 Structure du projet  
- 📜 **agent_mail.py** → script principal de l’agent  
- 🐋 **docker-compose.yml** → orchestration des services  
- 📁 **mongo_init/** → scripts d’initialisation MongoDB  
- 📝 **.env.example** → modèle de configuration  
- 📦 **requirements.txt** → dépendances Python  
- 🚫 **.gitignore** → exclusions Git  
- 📖 **README.md** → documentation  

---

## 🔑 Variables d’environnement attendues  

### 📧 IMAP (Gmail)  
- ✉️ **IMAP_HOST** → hôte IMAP (ex: `imap.gmail.com`)  
- 🔌 **IMAP_PORT** → port IMAP (ex: `993`)  
- 👤 **IMAP_USER** → adresse Gmail  
- 🔑 **IMAP_PASS** → mot de passe d’application Gmail  
- 📂 **IMAP_FOLDER** → dossier surveillé (ex: `INBOX`)  
- 🎯 **SENDER_FILTER** → adresse expéditeur filtrée  

### 🗄️ MongoDB  
- 🗄️ **MONGO_INITDB_ROOT_USERNAME** → super-utilisateur MongoDB  
- 🔐 **MONGO_INITDB_ROOT_PASSWORD** → mot de passe root MongoDB  
- 💾 **MONGO_DB** → base cible  
- 📊 **MONGO_COLLECTION** → collection cible  
- 👥 **APP_USER** → utilisateur applicatif  
- 🔑 **APP_PWD** → mot de passe applicatif  

### 🌐 Mongo Express  
- 🔒 **ME_CONFIG_BASICAUTH_USERNAME** → login Mongo Express  
- 🔑 **ME_CONFIG_BASICAUTH_PASSWORD** → mot de passe Mongo Express  
 
---

## 📦 Dépendances Python  
- 🐍 **pymongo >= 4.7**  
- ⚙️ **python-dotenv >= 1.0**  
---

🐼  
**— Batou**

