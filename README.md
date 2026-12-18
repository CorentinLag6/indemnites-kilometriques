# Cabinet Conseil — Simulateur d'indemnités kilométriques
Version 1.0, 18 décembre 2026. Application autonome en français, responsive, sans collecte des données saisies.

## 1. Essayer immédiatement
Décompressez l'archive, ouvrez le dossier site et double-cliquez sur index.html. Le calcul fonctionne hors connexion à partir du barème initial intégré. Aucun service externe ne reçoit les trajets ou les montants.

Le millésime URSSAF 2026 initial provient des tableaux publiés par l'URSSAF (page indiquant une vérification le 24 avril 2026) et comparés aux tableaux 2026 du ministère. Vérification documentaire le 18 décembre 2026. Le millésime social URSSAF et l'année de déclaration des revenus sont des notions distinctes ; le calculateur concerne les allocations forfaitaires de frais professionnels, pas la déclaration d'impôt complète.

## 2. Déployer sur votre propre GitHub
1. Créez un dépôt public vide sur https://github.com/new, appelé indemnites-kilometriques.
2. Importez TOUS les dossiers et fichiers de cette archive à la racine du dépôt, surtout le dossier caché .github/workflows. L'archive ZIP n'est pas à déposer telle quelle.
   Méthode recommandée : GitHub Desktop (Clone le dépôt vide, copiez le contenu décompressé dans le dossier cloné, Commit to main, Push origin). Ou utilisez Git :
   git clone https://github.com/VOTRE-COMPTE/indemnites-kilometriques.git
   Copiez le contenu de l'archive dans le dossier cloné.
   git add .
   git commit -m "Installation du simulateur"
   git push origin main
3. Dans Settings > Pages, choisissez Source : GitHub Actions. Vérifiez que Actions est autorisé et que le workflow dispose des autorisations nécessaires. Le dépôt doit utiliser main comme branche par défaut.
4. Si le premier lancement échoue parce que Pages n'était pas encore activé, ouvrez Actions > Vérification des barèmes et publication et relancez le job initial. Un push sur main publie le barème initial sans le déclarer automatiquement contrôlé.
5. Pour vérifier le mécanisme de mise à jour, sélectionnez Run workflow et ouvrez les logs. Une réussite vérifie les sources, enregistre la date réelle, commit les fichiers actualisés et déploie directement la version.
6. Accédez au lien donné par Settings > Pages (typiquement https://VOTRE-COMPTE.github.io/indemnites-kilometriques/).

Le workflow vérifie les pages chaque jour à 05:17 UTC (06:17 ou 07:17 heure de Paris selon saison). Github peut retarder un workflow ou désactiver les tâches planifiées d'un dépôt public après 60 jours d'inactivité : surveillez l'onglet Actions, l'âge de la date de contrôle sur le site et activez les notifications d'échec des workflows dans votre compte. Le programme peut être relancé manuellement à tout moment. GitHub Pages et les runners standards sont gratuits sur un dépôt public selon la documentation consultée ; aucune donnée client ne doit être déposée.

## 3. Mécanisme de contrôle
- Le programme Python lit les six tableaux complets URSSAF (les variantes mobiles à une tranche sont ignorées).
- Il valide le millésime URSSAF, les catégories de puissance, les seuils, les formules et les ordres de grandeur ; il compare chacune des valeurs au site du ministère de l'Économie.
- Si les deux sources concordent, il génère site/data/baremes.json et son équivalent JavaScript, garde les millésimes précédents, enregistre la date de contrôle et publie le site.
- Sur erreur HTTP, une structure HTML différente, un désaccord ou une réforme de la structure des calculs, il échoue : aucun nouveau fichier n'est publié. Le site conserve le dernier résultat et signale un contrôle absent ou trop ancien. Examiner les logs Actions. Une modification des coefficients à l'intérieur des mêmes règles est automatisable, mais une réforme structurelle nécessite une adaptation humaine.
- Historique : nouveaux millésimes conservés dans le fichier, changements à l'intérieur d'un même millésime dans les commits Git.
- Ne pas forcer une actualisation si les données ne sont pas validées. Contrôler les notifications GitHub.

## 4. Tests
Python 3.12 et Node.js 22 recommandés :
python -m unittest discover -s tests -p 'test_*.py'
node --test tests/calcul.test.cjs

Les tests d'extraction utilisent des fixtures HTML reconstruites à partir des tableaux documentés (pas de capture directe). La requête HTTP réelle vers l'URSSAF a été refusée par l'environnement de développement ; le premier lancement sur GitHub devra confirmer la compatibilité des deux pages réelles et les permissions de publication. Les pages peuvent évoluer ou bloquer la collecte automatisée. Le moteur de calcul, les seuils, les saisies invalides et le mécanisme de rejet des tableaux non conformes sont testés localement. Pas de vérification navigateur ou de déploiement GitHub réel à ce stade.

## 5. Sources
URSSAF : https://www.urssaf.fr/accueil/outils-documentation/taux-baremes/indemnites-kilometriques.html
Ministère : https://www.economie.gouv.fr/particuliers/impots-et-fiscalite/gerer-mon-impot-sur-le-revenu/impot-sur-le-revenu-tout-savoir-sur-le-bareme-des-frais-kilometriques
Arrêté du 27 mars 2023 : https://www.legifrance.gouv.fr/jorf/id/JORFTEXT000047416556
GitHub : https://docs.github.com/fr/actions/reference/workflows-and-actions/events-that-trigger-workflows
GitHub : https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site

## 6. Périmètre et limites
Automobiles, motos/scooters et cyclomoteurs, versions thermiques et électriques. Les coefficients électriques sont déjà majorés ; aucune seconde majoration. Distance annuelle entière par véhicule. Calcul en euros arrondi au centime ; vérifier les justificatifs, les conditions d'exonération sociale, les usages particuliers et l'année applicable avant utilisation. Pas de calcul de paie, pas de déduction fiscale complète, pas d'ajout de frais annexes.
