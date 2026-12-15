from app import app, config, mailjet
from flask import render_template, session, url_for, redirect, abort, flash, get_flashed_messages, request
from .forms import InscriptionForm, ConnexionForm, ProfilForm
from .help import is_logged, is_animateur, mdp_securise, get_current_datetime, generate_token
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

            sender_email = config.get("MAILJET_SENDER_EMAIL")
            sender_name = config.get("MAILJET_SENDER_NAME")
            user_email = email
            user_name = nom.upper() + " " + prenom.title()

            data = {
                "Messages": [
                    {
                        "From": {"Email": sender_email, "Name": sender_name},
                        "To": [{"Email": user_email, "Name": user_name}],
                        "Subject": "Bienvenue au Camping Campagnes 🌲",
                        "TextPart": (
                            f"Bonjour {user_name},\n\n"
                            f"Bienvenue au Camping Campagnes, niché au cœur des forêts de l'Est de la France !\n\n"
                            f"Votre compte a bien été créé. Vous pouvez dès à présent consulter notre "
                            f"programme d'animations et vous inscrire aux activités : randonnées en forêt, "
                            f"veillées autour du feu, balades à la découverte de la faune locale...\n\n"
                            f"Nous avons hâte de vous accueillir au grand air.\n\n"
                            f"À bientôt,\n"
                            f"L'équipe CampingCampagnes"
                        ),
                        "HTMLPart": (
                            f"<h2>Bienvenue au Camping Campagnes 🌲</h2>"
                            f"<p>Bonjour {user_name},</p>"
                            f"<p>Votre compte a bien été créé. Nous sommes ravis de vous accueillir "
                            f"au cœur des forêts de l'Est de la France.</p>"
                            f"<p>Vous pouvez dès à présent consulter notre programme d'animations "
                            f"et vous inscrire aux activités dans la rubrique \"Animations\" :</p>"
                            f"<ul>"
                            f"<li>Randonnées en forêt</li>"
                            f"<li>Atelier de couture</li>"
                            f"<li>Balades à la découverte de la faune locale</li>"
                            f"<li>Football</li>"
                            f"<li>Et même de l'informatique !</li>"
                            f"</ul>"
                            f"<p>Nous avons hâte de vous accueillir au grand air.</p>"
                            f"<p>À bientôt,<br>L'équipe CampingCampagnes</p>"
                        ),
                    }
                ]
            }

            try:
                mailjet.send.create(data=data)
            except:
                print(f"Echec de l'envoi de l'email à {user_email}")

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

        popup = ("Profil mis à jour.", "success")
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

@app.route("/suppression_compte_email", methods=["POST"])
def suppression_compte_email():
    if not is_logged(session):
        return redirect(url_for("connexion"))
    
    if is_animateur(session):
        return redirect("index")
    
    sender_email = config.get("MAILJET_SENDER_EMAIL")
    sender_name = config.get("MAILJET_SENDER_NAME")
    user_email = session["mail"]
    user_name = session["nom"].upper() + " " + session["prenom"].title()

    token = generate_token()
    confirmation_link = f"http://{config.get("SERVER_HOST")}:{config.get("SERVER_PORT")}/suppression_compte/{token}"
    DB.addTokenSuppression(session["id"], token)

    data = {
        "Messages": [
            {
                "From": {"Email": sender_email, "Name": sender_name},
                "To": [{"Email": user_email, "Name": user_name}],
                "Subject": "Confirmation de suppression de votre compte",
                "TextPart": (
                    f"Bonjour {user_name},\n\n"
                    f"Nous avons reçu une demande de suppression de votre compte.\n\n"
                    f"Pour confirmer, cliquez sur le lien suivant :\n"
                    f"{confirmation_link}\n\n"
                    f"Si vous n'êtes pas à l'origine de cette demande, ignorez simplement ce mail.\n\n"
                    f"Cordialement,\n"
                    f"{sender_name}"
                ),
                "HTMLPart": (
                    f"<p>Bonjour {user_name},</p>"
                    f"<p>Nous avons reçu une demande de suppression de votre compte.</p>"
                    f"<p>Pour confirmer, cliquez sur le lien suivant : "
                    f"<a href=\"{confirmation_link}\">{confirmation_link}</a></p>"
                    f"<p>Si vous n'êtes pas à l'origine de cette demande, ignorez simplement ce mail.</p>"
                    f"<p>Cordialement,<br>{sender_name}</p>"
                ),
            }
        ]
    }

    try:
        mailjet.send.create(data=data)
    except:
        print(f"Echec de l'envoi de l'email à {user_email}")

    popup = ("Un email de confirmation de suppresison de compte vous a été envoyé. Vérifiez vos spams.", "primary")
    flash(popup)
    return redirect(url_for("profil"))

@app.route("/suppression_compte/<token>")
def suppression_compte(token: str):
    if not is_logged(session):
        return redirect(url_for("connexion"))
    
    if is_animateur(session):
        return redirect(url_for("index"))

    res = DB.supprimerCompte(session["id"], token)

    if res:
        popup = ("Votre compte a été supprimé.", "success")
        session.clear()
    else:
        popup = ("Lien de suppression de compte incorrect.", "danger")

    flash(popup)
    return redirect(url_for("index"))

@app.route("/animations", methods=["GET", "POST"])
def animations():
    date = get_current_datetime()
    animations, creneaux = DB.listerCreneaux(date)
    logged = is_logged(session)
    animateur = is_animateur(session)
    return render_template("animations.html", animations=animations, creneaux=creneaux, is_logged=logged, is_animateur=animateur)

@app.route("/agenda")
def agenda():
    if not is_logged(session):
        return redirect(url_for("connexion"))

    if is_animateur(session):
        return redirect(url_for("index"))

    date = get_current_datetime()
    creneaux = DB.getCreneauxInscrit(session["id"], date)
    print(creneaux)
    return render_template("agenda.html", creneaux=creneaux, is_logged=True, is_animateur=False)

@app.route("/inscription_creneau/<int:creneau_id>", methods=["POST"])
def inscription_creneau(creneau_id: int):
    if not is_logged(session):
        return redirect(url_for("index"))

    if is_animateur(session):
        return redirect(url_for("index"))

    DB.inscriptionCreneau(session["id"], creneau_id)
    return redirect(url_for("animations"))

@app.route("/desinscription_creneau/<int:creneau_id>", methods=["POST"])
def desinscription_creneau(creneau_id: int):
    if not is_logged(session):
        return redirect(url_for("index"))

    if is_animateur(session):
        return redirect(url_for("index"))

    DB.desinscriptionCreneau(session["id"], creneau_id)
    return redirect(url_for(request.endpoint, **request.view_args))

@app.route("/planning", methods=["GET", "POST"])
def planning():
    if not is_logged(session):
        return redirect(url_for("connexion"))

    if not is_animateur(session):
        return redirect(url_for("index"))

    creneaux = DB.getCreneauxOfAnimateur(session["id"])
    return render_template("planning.html", creneaux=creneaux, is_logged=True, is_animateur=True)

@app.route("/appel", methods=["POST"])
def appel():
    sender_email = config.get("MAILJET_SENDER_EMAIL")
    sender_name = config.get("MAILJET_SENDER_NAME")

    libelle = request.form.get("libelle")
    date = request.form.get("date")
    absents = request.form.getlist("absents")

    for absent in absents:
        absent_email, absent_name = absent.split("/")
        data = {
            "Messages": [
                {
                    "From": {"Email": sender_email, "Name": sender_name},
                    "To": [{"Email": absent_email, "Name": absent_name}],
                    "Subject": f"Absence à l'animation {libelle}",
                    "TextPart": (
                        f"Bonjour {absent_name},\n\n"
                        f"Nous avons remarqué que vous avez été absent à l'animation "
                        f"{libelle} du {date}.\n\n"
                        f"Si vous avez eu un empêchement, n'hésitez pas à nous le faire savoir.\n\n"
                        f"Cordialement,\n"
                        f"{sender_name}"
                    ),
                    "HTMLPart": (
                        f"<p>Bonjour {absent_name},</p>"
                        f"<p>Nous avons remarqué que vous avez été absent à l'animation "
                        f"<b>{libelle}</b> du {date}.</p>"
                        f"<p>Si vous avez eu un empêchement, n'hésitez pas à nous le faire savoir.</p>"
                        f"<p>Cordialement,<br>{sender_name}</p>"
                    ),
                }
            ]
        }

        try:
            mailjet.send.create(data=data)
        except:
            print(f"Echec de l'envoi de l'email à {absent_email}")

    popup = ("Un email a été envoyé aux absents.", "success")
    if len(absents) >= 1:
        flash(popup)
    return redirect(url_for("planning"))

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
