# Atelier d’Ammoria

Première version du site vitrine de l’Atelier d’Ammoria, dédiée à l’impression 3D, au prototypage, aux objets personnalisés, aux pièces de remplacement et à la conception 3D.

## Aperçu

Le site est un site statique multi-pages, sans étape de compilation ni dépendance JavaScript :

- `index.html` : accueil et présentation des services ;
- `services.html` : détail des quatre prestations ;
- `realisations.html` : galerie filtrable ;
- `atelier.html` : histoire, valeurs et démarche ;
- `contact.html` : formulaire de devis, informations pratiques et FAQ.

**Tous les textes, projets et visuels sont temporaires.** Les illustrations de la galerie sont fictives et ne représentent pas des commandes clients. Les coordonnées, caractéristiques techniques, tarifs, délais et informations légales restent à renseigner.

## Identité visuelle

- Ivoire `#F7F3EC`
- Bleu pétrole `#173F45`
- Cuivre `#C8754B`
- Sauge `#9AAF9D`
- Titres : Sora
- Texte : Inter

Les polices sont chargées depuis Google Fonts, avec des polices système de secours. L’emblème et les illustrations sont des SVG locaux modifiables dans `assets/img/`.

## Lancer le site en local

Depuis la racine du dépôt :

```bash
python3 -m http.server 8000 --bind 127.0.0.1
```

Ouvrir ensuite `http://127.0.0.1:8000` dans un navigateur. Le serveur est volontairement limité à l’interface locale.

## Personnaliser les contenus

1. Remplacer les textes provisoires dans les cinq fichiers HTML.
2. Remplacer les SVG de `assets/img/` par les photos optimisées des réalisations et de l’atelier, en conservant des textes alternatifs exacts.
3. Ajouter l’e-mail, le téléphone éventuel, les réseaux sociaux, l’adresse de retrait et la zone de livraison.
4. Confirmer les matériaux, dimensions maximales, formats de fichiers, finitions et délais avant de les publier.
5. Ajouter les mentions légales et la politique de confidentialité nécessaires.
6. Retirer les bandeaux et libellés de démonstration lorsque tous les contenus sont validés.

## Connecter le formulaire de devis

Dans `contact.html`, renseigner l’attribut `data-endpoint` du formulaire :

```html
<form data-quote-form data-endpoint="https://votre-service.example/endpoint">
```

Le JavaScript envoie alors une requête `POST` avec un `FormData` et l’en-tête `Accept: application/json`. Le service doit accepter ce format, autoriser l’origine du site et gérer les protections anti-spam. Sans endpoint, le formulaire fonctionne uniquement en démonstration et n’envoie ni n’enregistre aucune donnée.

Avant activation, ajouter une information de confidentialité conforme aux données effectivement collectées et configurer l’adresse e-mail destinataire chez le fournisseur choisi.

## Structure des assets

```text
assets/
├── css/styles.css
├── img/
└── js/main.js
```

Le JavaScript gère le menu mobile, les filtres de la galerie, la présélection du service via l’URL et l’envoi du formulaire.

## Vérifications

```bash
node --check assets/js/main.js
python3 .github/scripts/validate_site.py
```

Le script de validation utilise uniquement la bibliothèque standard Python. Il contrôle les pages, les liens, les ancres, les labels, les SVG et les URLs de présélection, puis sert les ressources sur une interface locale éphémère pour vérifier leurs réponses HTTP.

Le workflow `.github/workflows/ci.yml` exécute ces contrôles sur chaque push et chaque pull request, avec des permissions GitHub limitées à la lecture du dépôt.

Le site peut être publié sur n’importe quel hébergement de fichiers statiques. Le formulaire nécessitera en plus le service externe configuré ci-dessus.
