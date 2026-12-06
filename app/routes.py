from app import app
from flask import render_template, session, url_for, redirect, abort, flash, get_flashed_messages, request
from .forms import InscriptionForm, ConnexionForm, ProfilForm
from .help import is_logged, is_animateur, mdp_securise, get_current_datetime
from .db import DB
import json

@app.route("/")
def index():
    logged = is_logged(session)
    animateur = is_animateur(session)
    return render_template("index.html", is_logged=logged, is_animateur=animateur)

@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if is_logged(session):
        return redirect(url_for("index"))

    form = InscriptionForm()
    popup = None

    if form.validate_on_submit():
        nom = form.nom.data
        prenom = form.prenom.data
        email = form.email.data
        mdp = form.mdp.data
        mdp_confirm = form.mdp_confirm.data
        ville = form.ville.data
        rue = form.rue.data
        code_postal = form.code_postal.data
        tel = form.tel.data

        if mdp != mdp_confirm:
            popup = ("Les mots de passe ne coïncident pas.", "danger")

        elif not mdp_securise(mdp):
            popup = ("Le mot de passe doit contenir 1 majuscule, 1 minuscule, 1 chiffre, 1 caractère spécial et au moins 12 caractères.", "danger")

        else:
            popup = DB.inscription(nom, prenom, email, mdp, ville, rue, code_postal, tel)
            flash(popup)
            return redirect(url_for("connexion"))

    logged = is_logged(session)
    animateur = is_animateur(session)
    flash(popup)
    return render_template("inscription.html", form=form, is_logged=logged, is_animateur=animateur)

@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    global session
    form = ConnexionForm()
    logged = is_logged(session)
    animateur = is_animateur(session)

    # POST
    if form.validate_on_submit():
        email = form.email.data
        mdp = form.mdp.data

        res = DB.connexion(email, mdp)

        # Creds invalides (res est le tuple de la popup)
        if isinstance(res, tuple):
            flash(res)
            return redirect(url_for("connexion"))

        # Copie des valeurs du res à session
        for key in ("id", "nom", "prenom", "mail", "ville", "rue", "codePostal", "telephone", "permission"):
            session[key] = res[key]

        return redirect(url_for("index"))

    # GET
    return render_template("connexion.html", form=form, is_logged=logged, is_animateur=animateur)

@app.route("/profil", methods=["GET", "POST"])
def profil():
    if not is_logged(session):
        return redirect(url_for("connexion"))

    form = ProfilForm()

    if form.validate_on_submit():
        nom = form.nom.data
        prenom = form.prenom.data
        ville = form.ville.data
        rue = form.rue.data
        code_postal = form.code_postal.data
        tel = form.tel.data

        DB.updateProfil(session["id"], nom, prenom, ville, rue, code_postal, tel)

        session["nom"] = nom
        session["prenom"] = prenom
        session["ville"] = ville
        session["rue"] = rue
        session["codePostal"] = code_postal
        session["tel"] = tel
        session.modified = True

        popup = ("Profil mis à jour.", "primary")
        flash(popup)
        return redirect(url_for("profil"))

    else:
        form.nom.data = session.get("nom")
        form.prenom.data = session.get("prenom")
        form.email.data = session.get("mail")
        form.ville.data = session.get("ville")
        form.rue.data = session.get("rue")
        form.code_postal.data = session.get("codePostal")
        form.tel.data = session.get("telephone")
        form.role.data = session.get("permission").title()

    return render_template("profil.html", form=form, is_logged=True, is_animateur=is_animateur(session))

@app.route("/deconnexion")
def deconnexion():
    session.clear()
    return redirect(url_for("index"))

@app.route("/desinscription", methods=["POST"])
def desinscription():
    if not is_logged(session):
        return redirect(url_for("connexion"))
    
    if is_animateur(session):
        return redirect("index")
    
    DB.desinscrire(session["id"])
    session.clear()
    return redirect(url_for("index"))

@app.route("/animations", methods=["GET", "POST"])
def animations():
    date = get_current_datetime()
    creneaux = DB.listerCreneaux(date)
    logged = is_logged(session)
    animateur = is_animateur(session)
    # TODO pouvoir s'inscrire uniquement si logged et pas animateur
    return render_template("animations.html", creneaux=creneaux, is_logged=logged, is_animateur=animateur)

@app.route("/agenda")
def agenda():
    if not is_logged(session):
        return redirect(url_for("connexion"))

    if is_animateur(session):
        return redirect(url_for("index"))

    date = get_current_datetime()
    creneaux = DB.getCreneauxInscrit(session["id"], date)
    return render_template("agenda.html", creneaux=creneaux, is_logged=True, is_animateur=False)

@app.route("/planning", methods=["GET", "POST"])
def planning():
    if not is_logged(session):
        return redirect(url_for("connexion"))

    if not is_animateur(session):
        return redirect(url_for("index"))

    animations = DB.getAnimationsOfAnimateur(session["id"])
    # TODO pouvoir faire l'appel avec checkboxes
    return render_template("planning.html", animations=animations, is_logged=True, is_animateur=True)

@app.route("/chatbot")
def chatbot():
    if not is_logged(session):
        return redirect(url_for("connexion"))

    return render_template("chatbot.html", is_logged=True, is_animateur=is_animateur(session))

@app.route("/chatbot/send", methods=["POST"])
def chatbot_send():
    data = json.loads(request.get_data())
    prompt = data["prompt"]
    # TODO utiliser l'API web UI pour interroger un model
    return 'test'
