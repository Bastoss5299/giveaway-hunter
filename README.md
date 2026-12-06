# Giveaway Hunter v2

Bot de veille RSS pour repérer des concours publics et conserver les résultats dans `giveaways.json`.

## Filtre
- Valeur minimale : **200 €**.
- Catégories : trottinettes électriques, vélos électriques, gaming, PC, cartes graphiques, smartphones, consoles, drones, TV et high-tech.
- Un concours n'est retenu que si une valeur en euros d'au moins 200 € apparaît explicitement dans le titre ou le résumé du flux. Le montant reste à vérifier : ce n'est pas une estimation certifiée.

## Déploiement GitHub Actions
1. Crée un dépôt GitHub.
2. Téléverse tous les fichiers de ce dossier, y compris `.github/workflows/scan.yml`.
3. Dans `Settings > Actions > General`, vérifie que le workflow a le droit de lire et d'écrire le contenu du dépôt si nécessaire.
4. Ajoute des URL de flux RSS publics dans `feeds.txt`.
5. Ouvre l'onglet `Actions`, sélectionne `Giveaway Hunter scan`, puis `Run workflow` pour tester.
6. Ensuite, le workflow se déclenche deux fois par heure. GitHub peut retarder les tâches programmées.

## Limites importantes
- Ce projet lit les flux RSS que tu ajoutes. Il ne garantit pas la couverture de tous les posts Instagram, TikTok, YouTube, X ou Discord.
- Il ne se connecte pas aux comptes sociaux et ne réalise pas les participations. Les plateformes ont des règles, API et conditions différentes.
- Vérifie les conditions officielles, la date, le pays autorisé et l'âge minimum avant toute participation. Ne fournis pas de mot de passe, de code de connexion ou de données personnelles au bot.
- Pas de faux comptes, de participations répétées, de spam, de CAPTCHA contourné ou d'automatisation contraire aux règles.
