# CampingCampagnes-Web
CampingCampagnes-Web  est un site web permettant à des visiteurs de s'inscrire à des animations ainsi qu'une interface de consultation des animations. Il propose aussi une interface d'administration pour les animateurs afin de signaler une absence d'un animateur à une animation.
# Prérequis
- [Python](https://www.python.org/) : `sudo apt install python3`
- Un compte [MailJet](https://www.mailjet.com/) pour l'envoi d'emails

# Installation
- Clonez le projet : `git clone https://github.com/AntE204/CampingCampagnes-Web.git`
- Rentrez dans le dossier : `cd CampingCampagnes-Web`
- Créez un environement virtuel pour les dépendances : `python3 -m venv venv`
- Activez l'environnement : `. ./venv/bin/activate`
- Installez les dépendances : `./venv/bin/pip install -r requirements.txt`
- Dans MySQL / MariaDB, créez une base de données
- Dans cette base, importez le fichier `campingcampagnes.sql` pour créer les tables (vides) de la base
- Configuez le fichier `config.json`
- Lancez le serveur : `python3 ./run.py`

# Fonctionnalités
## Visiteurs
- Création de compte
- Consultation et modification du profil
- Suppression du compte avec email de confirmation
- Consultation des animations
- Inscription et désinscription aux créneaux d'une animation
## Administration
- Consultation des animations
- Consultation du planning des animations futures
- Appel avec envoi d'email aux absents d'une animation
