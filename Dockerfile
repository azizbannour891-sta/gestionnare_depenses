# Utilise l'image officielle Python
FROM python:3.10-slim

# Définit le dossier de travail dans le container
WORKDIR /app

# Empêche Python d'écrire des fichiers .pyc et permet l'affichage des logs en temps réel
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

# Installe les dépendances
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copie tout le reste de ton projet
COPY . .

# Expose le port 8000
EXPOSE 8000

# Commande pour lancer Django
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]